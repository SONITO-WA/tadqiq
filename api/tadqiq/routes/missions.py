from typing import Literal

from fastapi import APIRouter

from .. import schemas
from ..acces import Auditeur, Chef, Connecte, Connexion, Equipe
from ..repositories import missions as missions_repo
from ..repositories import utilisateurs as utilisateurs_repo
from ..services import evaluations, missions

routeur = APIRouter()


@routeur.get("/a-traiter")
def a_traiter(utilisateur: Connecte, cx: Connexion):
    return missions_repo.a_traiter(cx, utilisateur.id)


@routeur.get("/controles")
def controles(_: Equipe, cx: Connexion):
    return missions_repo.catalogue(cx)


@routeur.get("/utilisateurs")
def utilisateurs(role: Literal["AUDITEUR", "AUDITE"], _: Equipe, cx: Connexion):
    return utilisateurs_repo.par_role(cx, role)


@routeur.get("/missions")
def liste(utilisateur: Equipe, cx: Connexion):
    return missions_repo.liste_pour(cx, utilisateur.id)


@routeur.post("/missions", status_code=201)
def creer(saisie: schemas.NouvelleMission, chef: Chef, cx: Connexion):
    return {"id": missions.creer(cx, chef, **saisie.model_dump())}


@routeur.get("/missions/{mission_id}")
def dossier(mission_id: int, utilisateur: Equipe, cx: Connexion):
    return missions.dossier(cx, mission_id, utilisateur)


@routeur.put("/evaluations/{evaluation_id}", status_code=204)
def evaluer(evaluation_id: int, saisie: schemas.Evaluation, auditeur: Auditeur, cx: Connexion):
    evaluations.evaluer(cx, evaluation_id, auditeur, saisie.resultat, saisie.commentaire)


@routeur.post("/evaluations/{evaluation_id}/preuves", status_code=204)
def joindre(evaluation_id: int, saisie: schemas.PreuveJointe, auditeur: Auditeur, cx: Connexion):
    evaluations.joindre_preuve(cx, evaluation_id, auditeur, saisie.preuve_id)
