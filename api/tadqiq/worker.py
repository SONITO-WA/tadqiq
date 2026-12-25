"""Produit les rapports demandés, hors des requêtes web.

    python -m tadqiq.worker

Une demande est réservée avec un bail : si le worker meurt, le bail expire et un autre la reprend.
Le rapport et la fin de la demande sont écrits dans la même transaction, et `rapport.outbox_id`
est unique : une demande ne donne jamais deux rapports.
"""

import hashlib
import logging
import os
import socket
import time

import oracledb

from . import rapport_pdf
from .db import reserve
from .repositories import constats as constats_repo
from .repositories import missions as missions_repo
from .repositories import preuves as preuves_repo
from .repositories import rapports as repo
from .repositories import recommandations as recommandations_repo

BAIL_SECONDES = 120
TENTATIVES_MAX = 3
ATTENTE_SECONDES = 2

journal = logging.getLogger("tadqiq.worker")


def prendre(cx: oracledb.Connection, worker: str, bail_secondes: int = BAIL_SECONDES) -> dict | None:
    while True:
        demande = repo.suivante_a_traiter(cx)
        if demande is None:
            cx.rollback()
            return None
        if demande["tentatives"] < TENTATIVES_MAX:
            repo.reserver(cx, demande["id"], worker, bail_secondes)
            cx.commit()
            return demande
        # Une demande qui fait mourir le worker à chaque fois ne doit pas bloquer la file.
        repo.signaler_echec(cx, demande["id"], "ECHEC", f"Abandon après {TENTATIVES_MAX} tentatives.")
        cx.commit()


def rassembler(cx: oracledb.Connection, mission_id: int) -> dict:
    mission = missions_repo.par_id(cx, mission_id)
    mission["equipe"] = missions_repo.equipe(cx, mission_id)
    constats = []
    for resume in constats_repo.de_la_mission(cx, mission_id):
        if resume["statut"] != "VALIDE":
            continue
        constat = constats_repo.par_id(cx, resume["id"])
        constat["preuves"] = preuves_repo.du_constat(cx, constat["id"])
        constat["recommandations"] = recommandations_repo.du_constat(cx, constat["id"])
        constats.append(constat)
    cites = {c["controle_reference"] for c in constats}
    preuves = {p["reference"]: p for c in constats for p in c["preuves"]}
    return {
        "mission": mission,
        "constats": constats,
        "controles": [e for e in missions_repo.evaluations(cx, mission_id) if e["reference"] in cites],
        "preuves": sorted(preuves.values(), key=lambda p: (len(p["reference"]), p["reference"])),
    }


def enregistrer(cx: oracledb.Connection, demande: dict, worker: str, contenu: bytes) -> bool:
    if not repo.toujours_a_moi(cx, demande["id"], worker):
        cx.rollback()
        return False
    repo.enregistrer(cx, demande["id"], demande["mission_id"], contenu, hashlib.sha256(contenu).hexdigest())
    repo.terminer(cx, demande["id"])
    cx.commit()
    return True


def traiter_suivante(cx: oracledb.Connection, worker: str, bail_secondes: int = BAIL_SECONDES) -> bool:
    demande = prendre(cx, worker, bail_secondes)
    if demande is None:
        return False
    try:
        contenu = rapport_pdf.produire(rassembler(cx, demande["mission_id"]))
        if enregistrer(cx, demande, worker, contenu):
            journal.info("Demande %s : rapport enregistré.", demande["id"])
        else:
            journal.warning("Demande %s reprise par un autre worker : résultat abandonné.", demande["id"])
    except Exception as erreur:
        cx.rollback()
        journal.exception("Demande %s en échec.", demande["id"])
        # tentatives a été lu avant la réservation de cet essai.
        dernier_essai = demande["tentatives"] + 1 >= TENTATIVES_MAX
        repo.signaler_echec(cx, demande["id"], "ECHEC" if dernier_essai else "EN_ATTENTE", str(erreur))
        cx.commit()
    return True


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    worker = f"{socket.gethostname()}-{os.getpid()}"
    journal.info("Worker %s en attente de demandes. Ctrl+C pour arrêter.", worker)
    try:
        while True:
            try:
                with reserve().acquire() as cx:
                    occupe = traiter_suivante(cx, worker)
            except oracledb.Error:
                journal.exception("Base indisponible, nouvel essai.")
                occupe = False
            if not occupe:
                time.sleep(ATTENTE_SECONDES)
    except KeyboardInterrupt:
        journal.info("Arrêt demandé.")


if __name__ == "__main__":
    main()
