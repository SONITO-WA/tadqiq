from typing import Annotated

from fastapi import APIRouter, Cookie, Response

from .. import schemas
from ..acces import COOKIE, Connecte, Connexion
from ..repositories import utilisateurs as utilisateurs_repo
from ..services import authentification

routeur = APIRouter()


@routeur.post("/connexion")
def connexion(saisie: schemas.Connexion, reponse: Response, cx: Connexion):
    jeton, utilisateur = authentification.connecter(cx, saisie.courriel, saisie.mot_de_passe)
    reponse.set_cookie(COOKIE, jeton, httponly=True, samesite="lax",
                       max_age=utilisateurs_repo.DUREE_SESSION_HEURES * 3600)
    return utilisateur


@routeur.post("/deconnexion", status_code=204)
def deconnexion(reponse: Response, _: Connecte, cx: Connexion,
                jeton: Annotated[str, Cookie(alias=COOKIE)]):
    authentification.deconnecter(cx, jeton)
    reponse.delete_cookie(COOKIE)


@routeur.get("/moi")
def moi(utilisateur: Connecte):
    return utilisateur
