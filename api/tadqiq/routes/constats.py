from fastapi import APIRouter

from .. import schemas
from ..acces import Auditeur, Chef, Connexion, Equipe
from ..services import constats

routeur = APIRouter()


@routeur.post("/missions/{mission_id}/constats", status_code=201)
def creer(mission_id: int, saisie: schemas.SaisieConstat, auditeur: Auditeur, cx: Connexion):
    return {"id": constats.creer(cx, mission_id, auditeur, saisie.model_dump())}


@routeur.get("/constats/{constat_id}")
def lire(constat_id: int, utilisateur: Equipe, cx: Connexion):
    return constats.lire(cx, constat_id, utilisateur)


@routeur.put("/constats/{constat_id}", status_code=204)
def modifier(constat_id: int, saisie: schemas.SaisieConstat, auditeur: Auditeur, cx: Connexion):
    constats.modifier(cx, constat_id, auditeur, saisie.model_dump())


@routeur.post("/constats/{constat_id}/acceptation", status_code=204)
def accepter(constat_id: int, auditeur: Auditeur, cx: Connexion):
    constats.accepter(cx, constat_id, auditeur)


@routeur.post("/constats/{constat_id}/rejet", status_code=204)
def rejeter(constat_id: int, saisie: schemas.Motif, auditeur: Auditeur, cx: Connexion):
    constats.rejeter(cx, constat_id, auditeur, saisie.motif)


@routeur.post("/constats/{constat_id}/soumission", status_code=204)
def soumettre(constat_id: int, auditeur: Auditeur, cx: Connexion):
    constats.soumettre(cx, constat_id, auditeur)


@routeur.post("/constats/{constat_id}/validation", status_code=204)
def valider(constat_id: int, chef: Chef, cx: Connexion):
    constats.valider(cx, constat_id, chef)


@routeur.post("/constats/{constat_id}/renvoi", status_code=204)
def renvoyer(constat_id: int, saisie: schemas.Remarque, chef: Chef, cx: Connexion):
    constats.renvoyer(cx, constat_id, chef, saisie.remarque)
