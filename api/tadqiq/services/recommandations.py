import oracledb

from ..acces import Utilisateur, exiger_membre
from ..erreurs import conflit, introuvable, invalide
from ..repositories import recommandations as repo
from . import preuves


def miennes(cx: oracledb.Connection, audite: Utilisateur) -> list[dict]:
    recommandations = repo.du_responsable(cx, audite.id)
    liens = repo.liens_preuves(cx, [r["id"] for r in recommandations])
    for recommandation in recommandations:
        recommandation["preuves"] = [p for p in liens if p["recommandation_id"] == recommandation["id"]]
    return recommandations


def _la_mienne(cx: oracledb.Connection, recommandation_id: int, audite: Utilisateur, etat: str) -> dict:
    recommandation = repo.verrouiller(cx, recommandation_id)
    # Même réponse pour « n'existe pas » et « n'est pas à vous » : rien ne fuit.
    if (recommandation is None or recommandation["responsable_id"] != audite.id
            or recommandation["statut_constat"] != "VALIDE"):
        raise introuvable("Recommandation")
    _exiger_etat(recommandation, etat)
    return recommandation


def _de_mon_equipe(cx: oracledb.Connection, recommandation_id: int, auditeur: Utilisateur) -> dict:
    recommandation = repo.verrouiller(cx, recommandation_id)
    if recommandation is None:
        raise introuvable("Recommandation")
    exiger_membre(cx, auditeur, recommandation["mission_id"])
    _exiger_etat(recommandation, "REALISEE")
    return recommandation


def _exiger_etat(recommandation: dict, etat: str) -> None:
    if recommandation["etat"] != etat:
        raise conflit("L'état actuel de la recommandation ne permet pas cette action. Rechargez la page.")


def demarrer(cx: oracledb.Connection, recommandation_id: int, audite: Utilisateur) -> None:
    _la_mienne(cx, recommandation_id, audite, "OUVERTE")
    repo.changer_etat(cx, recommandation_id, "EN_COURS")
    cx.commit()


def declarer_realisee(cx: oracledb.Connection, recommandation_id: int, audite: Utilisateur,
                      nom: str, contenu: bytes) -> None:
    recommandation = _la_mienne(cx, recommandation_id, audite, "EN_COURS")
    preuve = preuves.enregistrer(cx, recommandation["mission_id"], audite, nom, contenu)
    repo.joindre_preuve(cx, recommandation["mission_id"], recommandation_id, preuve["id"])
    repo.changer_etat(cx, recommandation_id, "REALISEE")
    cx.commit()


def clore(cx: oracledb.Connection, recommandation_id: int, auditeur: Utilisateur) -> None:
    _de_mon_equipe(cx, recommandation_id, auditeur)
    repo.changer_etat(cx, recommandation_id, "CLOSE")
    cx.commit()


def renvoyer(cx: oracledb.Connection, recommandation_id: int, auditeur: Utilisateur, motif: str) -> None:
    _de_mon_equipe(cx, recommandation_id, auditeur)
    if not motif.strip():
        raise invalide("Écrivez pourquoi la réalisation est refusée.")
    repo.changer_etat(cx, recommandation_id, "EN_COURS", motif.strip())
    cx.commit()
