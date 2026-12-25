import csv
import datetime as dt
import hashlib
from pathlib import PurePath

import oracledb

from ..acces import AUDITE, Utilisateur, exiger_membre
from ..erreurs import ErreurMetier, introuvable, invalide
from ..repositories import missions as missions_repo
from ..repositories import preuves as repo

TAILLE_MAX = 10 * 1024 * 1024

# La signature en tête de fichier fait foi ; l'extension et le type annoncé sont ignorés.
SIGNATURES = {b"%PDF-": "application/pdf", b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg"}


def type_reel(nom: str, contenu: bytes) -> str:
    if not contenu:
        raise invalide("Le fichier est vide.")
    if len(contenu) > TAILLE_MAX:
        raise ErreurMetier(413, "Le fichier dépasse 10 Mo.")
    for signature, type_mime in SIGNATURES.items():
        if contenu.startswith(signature):
            return type_mime
    if PurePath(nom).suffix.lower() == ".csv" and _ressemble_a_un_csv(contenu):
        return "text/csv"
    raise ErreurMetier(415, "Seuls les fichiers PDF, PNG, JPEG et CSV (en UTF-8) sont acceptés.")


def _ressemble_a_un_csv(contenu: bytes) -> bool:
    if b"\x00" in contenu:
        return False
    try:
        premiere_ligne = contenu.decode("utf-8-sig").splitlines()[0]
        return len(next(csv.reader([premiere_ligne], delimiter=_separateur(premiere_ligne)))) > 1
    except (UnicodeDecodeError, IndexError, csv.Error):
        return False


def _separateur(entete: str) -> str:
    return ";" if ";" in entete else ","


def enregistrer(cx: oracledb.Connection, mission_id: int, auteur: Utilisateur, nom: str, contenu: bytes) -> dict:
    """Ajoute la preuve à la transaction en cours ; l'appelant la valide."""
    type_mime = type_reel(nom, contenu)
    nom_propre = PurePath(nom.replace("\\", "/")).name[-255:] or "preuve"
    preuve_id = repo.creer(
        cx,
        mission_id=mission_id,
        numero=missions_repo.numero_suivant(cx, mission_id, "preuve"),
        nom_fichier=nom_propre,
        type_mime=type_mime,
        contenu=contenu,
        sha256=hashlib.sha256(contenu).hexdigest(),
        deposee_par=auteur.id,
    )
    return repo.par_id(cx, preuve_id)


def deposer(cx: oracledb.Connection, mission_id: int, auteur: Utilisateur, nom: str, contenu: bytes) -> dict:
    exiger_membre(cx, auteur, mission_id)
    preuve = enregistrer(cx, mission_id, auteur, nom, contenu)
    cx.commit()
    return preuve


def accessible(cx: oracledb.Connection, preuve_id: int, utilisateur: Utilisateur) -> dict:
    preuve = repo.par_id(cx, preuve_id)
    if preuve is None:
        raise introuvable("Preuve")
    if utilisateur.role == AUDITE:
        if not repo.est_dans_une_recommandation_de(cx, preuve_id, utilisateur.id):
            raise introuvable("Preuve")
    else:
        exiger_membre(cx, utilisateur, preuve["mission_id"])
    return preuve


def verifier_empreinte(cx: oracledb.Connection, preuve_id: int, utilisateur: Utilisateur) -> dict:
    preuve = accessible(cx, preuve_id, utilisateur)
    calculee = hashlib.sha256(repo.contenu(cx, preuve_id)).hexdigest()
    return {
        "identique": calculee == preuve["sha256"],
        "sha256_enregistre": preuve["sha256"],
        "sha256_calcule": calculee,
        "verifie_le": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
