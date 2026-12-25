import datetime as dt

import oracledb

from ..acces import AUDITEUR, Utilisateur, exiger_membre
from ..erreurs import introuvable, invalide
from ..repositories import constats as constats_repo
from ..repositories import imports_erp as imports_repo
from ..repositories import missions as repo
from ..repositories import preuves as preuves_repo
from ..repositories import recommandations as recommandations_repo
from ..repositories import utilisateurs as utilisateurs_repo


def creer(cx: oracledb.Connection, chef: Utilisateur, *, intitule: str, perimetre: str, date_debut: dt.date,
          date_fin: dt.date, auditeur_ids: list[int], controle_ids: list[int]) -> int:
    if date_fin < date_debut:
        raise invalide("La date de fin précède la date de début.")
    if not all(utilisateurs_repo.a_le_role(cx, i, AUDITEUR) for i in auditeur_ids):
        raise invalide("L'équipe ne peut contenir que des auditeurs.")
    catalogue = {controle["id"] for controle in repo.catalogue(cx)}
    if not set(controle_ids) <= catalogue:
        raise invalide("Un des contrôles choisis n'existe pas.")

    mission_id = repo.creer(cx, intitule=intitule, perimetre=perimetre, date_debut=date_debut,
                            date_fin=date_fin, chef_id=chef.id, donnees_fictives=False)
    for utilisateur_id in {chef.id, *auditeur_ids}:
        repo.ajouter_membre(cx, mission_id, utilisateur_id)
    for controle_id in set(controle_ids):
        repo.retenir_controle(cx, mission_id, controle_id)
    cx.commit()
    return mission_id


def dossier(cx: oracledb.Connection, mission_id: int, utilisateur: Utilisateur) -> dict:
    """Tout le dossier d'une mission en une réponse : la marge relie ses éléments entre eux."""
    mission = repo.par_id(cx, mission_id)
    if mission is None:
        raise introuvable("Mission")
    exiger_membre(cx, utilisateur, mission_id)

    evaluations = repo.evaluations(cx, mission_id)
    constats = constats_repo.de_la_mission(cx, mission_id)
    _rattacher(evaluations, preuves_repo.liens_evaluations(cx, mission_id), "evaluation_id")
    _rattacher(constats, preuves_repo.liens_constats(cx, mission_id), "constat_id")
    return {
        **mission,
        "equipe": repo.equipe(cx, mission_id),
        "evaluations": evaluations,
        "preuves": preuves_repo.de_la_mission(cx, mission_id),
        "constats": constats,
        "recommandations": recommandations_repo.de_la_mission(cx, mission_id),
        "imports": imports_repo.de_la_mission(cx, mission_id),
    }


def _rattacher(objets: list[dict], liens: list[dict], cle: str) -> None:
    par_objet: dict[int, list[int]] = {}
    for lien in liens:
        par_objet.setdefault(lien[cle], []).append(lien["preuve_id"])
    for objet in objets:
        objet["preuve_ids"] = par_objet.get(objet["id"], [])
