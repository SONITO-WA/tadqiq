import oracledb

from ..acces import Utilisateur, exiger_membre
from ..erreurs import introuvable, invalide
from ..repositories import missions as repo
from ..repositories import preuves as preuves_repo


def _evaluation_de_mon_equipe(cx: oracledb.Connection, evaluation_id: int, auditeur: Utilisateur) -> dict:
    evaluation = repo.evaluation(cx, evaluation_id)
    if evaluation is None:
        raise introuvable("Contrôle de la mission")
    exiger_membre(cx, auditeur, evaluation["mission_id"])
    return evaluation


def evaluer(cx: oracledb.Connection, evaluation_id: int, auditeur: Utilisateur, resultat: str,
            commentaire: str | None) -> None:
    _evaluation_de_mon_equipe(cx, evaluation_id, auditeur)
    commentaire = (commentaire or "").strip() or None
    if resultat != "CONFORME" and commentaire is None:
        raise invalide("Un commentaire est obligatoire pour ce résultat.",
                       [{"champ": "commentaire", "message": "Écrivez ce qui justifie ce résultat."}])
    repo.evaluer(cx, evaluation_id, resultat, commentaire, auditeur.id)
    cx.commit()


def joindre_preuve(cx: oracledb.Connection, evaluation_id: int, auditeur: Utilisateur, preuve_id: int) -> None:
    evaluation = _evaluation_de_mon_equipe(cx, evaluation_id, auditeur)
    preuve = preuves_repo.par_id(cx, preuve_id)
    if preuve is None or preuve["mission_id"] != evaluation["mission_id"]:
        raise invalide("Cette preuve n'appartient pas à la mission.")
    preuves_repo.joindre_a_evaluation(cx, evaluation["mission_id"], evaluation_id, preuve_id)
    cx.commit()
