"""Le worker peut mourir à tout moment : jamais de rapport perdu ni en double."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tadqiq import worker
from tadqiq.db import reserve

API = Path(__file__).resolve().parents[1]

# Un worker qui réserve la demande puis reste bloqué, pour être tué en plein travail.
WORKER_BLOQUE = """
import time
from tadqiq.db import reserve
from tadqiq.worker import prendre
with reserve().acquire() as cx:
    assert prendre(cx, "worker-tue", bail_secondes=2)
    print("pris", flush=True)
    time.sleep(60)
"""


@pytest.fixture()
def demande(mission, clients, proprietaire):
    with proprietaire.cursor() as curseur:
        curseur.execute("update outbox set statut = 'ECHEC' where statut in ('EN_ATTENTE', 'EN_COURS')")
    proprietaire.commit()
    constat_id = mission.constat_soumis()
    clients["chef"].post(f"/api/constats/{constat_id}/validation")
    reponse = clients["chef"].post(f"/api/missions/{mission.id}/rapports")
    assert reponse.status_code == 202
    return reponse.json()["demande_id"]


def rapports(cx, demande_id) -> int:
    with cx.cursor() as curseur:
        curseur.execute("select count(*) from rapport where outbox_id = :d", d=demande_id)
        return curseur.fetchone()[0]


def test_worker_tue_puis_relance(demande, cx):
    processus = subprocess.Popen([sys.executable, "-c", WORKER_BLOQUE], cwd=API, env=os.environ.copy(),
                                 stdout=subprocess.PIPE, text=True)
    try:
        assert processus.stdout.readline().strip() == "pris"
    finally:
        processus.kill()
        processus.wait()

    with reserve().acquire() as autre:
        assert worker.traiter_suivante(autre, "worker-2") is False, "le bail court encore"
        time.sleep(3)
        assert worker.traiter_suivante(autre, "worker-2") is True
        assert worker.traiter_suivante(autre, "worker-2") is False
    assert rapports(cx, demande) == 1


def test_un_worker_depasse_n_ecrit_rien(demande, cx):
    with reserve().acquire() as lent, reserve().acquire() as rapide:
        tache = worker.prendre(lent, "lent", bail_secondes=1)
        time.sleep(2)
        assert worker.traiter_suivante(rapide, "rapide") is True
        assert worker.enregistrer(lent, tache, "lent", b"%PDF-en-retard") is False
    assert rapports(cx, demande) == 1


def test_abandon_apres_trois_essais(demande, cx, monkeypatch):
    def echouer(_rapport):
        raise RuntimeError("mise en page impossible")

    monkeypatch.setattr(worker.rapport_pdf, "produire", echouer)
    with reserve().acquire() as connexion:
        essais = 0
        while worker.traiter_suivante(connexion, "w"):
            essais += 1
    assert essais == 3
    with cx.cursor() as curseur:
        curseur.execute("select statut, erreur from outbox where id = :d", d=demande)
        assert curseur.fetchone() == ("ECHEC", "mise en page impossible")
    assert rapports(cx, demande) == 0
