import oracledb

from ..acces import Utilisateur, exiger_membre
from ..erreurs import conflit, introuvable
from ..repositories import constats as constats_repo
from ..repositories import rapports as repo


def demander(cx: oracledb.Connection, mission_id: int, chef: Utilisateur) -> int:
    exiger_membre(cx, chef, mission_id)
    if not any(c["statut"] == "VALIDE" for c in constats_repo.de_la_mission(cx, mission_id)):
        raise conflit("Aucun constat validé : le rapport serait vide.")
    # L'index unique refuse une seconde demande active, même si deux clics arrivent ensemble.
    demande_id = repo.demander(cx, mission_id, chef.id)
    cx.commit()
    return demande_id


def liste(cx: oracledb.Connection, mission_id: int, utilisateur: Utilisateur) -> list[dict]:
    exiger_membre(cx, utilisateur, mission_id)
    return repo.de_la_mission(cx, mission_id)


def pdf(cx: oracledb.Connection, rapport_id: int, utilisateur: Utilisateur) -> tuple[int, bytes]:
    rapport = repo.par_id(cx, rapport_id)
    if rapport is None:
        raise introuvable("Rapport")
    exiger_membre(cx, utilisateur, rapport["mission_id"])
    return rapport["mission_id"], rapport["contenu"]
