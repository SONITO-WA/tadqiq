from fastapi import APIRouter, Response

from .. import schemas
from ..acces import Audite, Auditeur, Chef, Connexion, Equipe
from ..services import rapports, recommandations
from .preuves import Fichier, lire_fichier

routeur = APIRouter()


@routeur.get("/mes-recommandations")
def miennes(audite: Audite, cx: Connexion):
    return recommandations.miennes(cx, audite)


@routeur.post("/recommandations/{recommandation_id}/demarrage", status_code=204)
def demarrer(recommandation_id: int, audite: Audite, cx: Connexion):
    recommandations.demarrer(cx, recommandation_id, audite)


@routeur.post("/recommandations/{recommandation_id}/realisation", status_code=204)
def realiser(recommandation_id: int, fichier: Fichier, audite: Audite, cx: Connexion):
    recommandations.declarer_realisee(cx, recommandation_id, audite, fichier.filename or "preuve",
                                      lire_fichier(fichier))


@routeur.post("/recommandations/{recommandation_id}/cloture", status_code=204)
def clore(recommandation_id: int, auditeur: Auditeur, cx: Connexion):
    recommandations.clore(cx, recommandation_id, auditeur)


@routeur.post("/recommandations/{recommandation_id}/renvoi", status_code=204)
def renvoyer(recommandation_id: int, saisie: schemas.Motif, auditeur: Auditeur, cx: Connexion):
    recommandations.renvoyer(cx, recommandation_id, auditeur, saisie.motif)


@routeur.get("/missions/{mission_id}/rapports")
def liste(mission_id: int, utilisateur: Equipe, cx: Connexion):
    return rapports.liste(cx, mission_id, utilisateur)


@routeur.post("/missions/{mission_id}/rapports", status_code=202)
def demander(mission_id: int, chef: Chef, cx: Connexion):
    return {"demande_id": rapports.demander(cx, mission_id, chef)}


@routeur.get("/rapports/{rapport_id}/pdf")
def pdf(rapport_id: int, utilisateur: Equipe, cx: Connexion):
    mission_id, contenu = rapports.pdf(cx, rapport_id, utilisateur)
    return Response(
        contenu,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="rapport-mission-{mission_id}-{rapport_id}.pdf"',
                 "X-Content-Type-Options": "nosniff"},
    )
