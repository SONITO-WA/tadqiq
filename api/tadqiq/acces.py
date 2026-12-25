"""Qui est connecté, avec quel rôle, et sur quelle mission."""

from dataclasses import dataclass
from typing import Annotated

import oracledb
from fastapi import Depends, Request

from .db import connexion
from .erreurs import ErreurMetier, interdit
from .repositories import missions as missions_repo
from .repositories import utilisateurs as utilisateurs_repo
from .securite import empreinte_jeton

COOKIE = "tadqiq_session"
AUDITEUR, CHEF, AUDITE = "AUDITEUR", "CHEF_MISSION", "AUDITE"


@dataclass(frozen=True)
class Utilisateur:
    id: int
    nom: str
    courriel: str
    role: str


Connexion = Annotated[oracledb.Connection, Depends(connexion)]


def utilisateur_courant(requete: Request, cx: Connexion) -> Utilisateur:
    jeton = requete.cookies.get(COOKIE)
    ligne = utilisateurs_repo.par_session(cx, empreinte_jeton(jeton)) if jeton else None
    if ligne is None:
        raise ErreurMetier(401, "Connectez-vous pour continuer.")
    # Lu par les triggers : le journal d'audit nomme la personne, pas le compte Oracle.
    cx.client_identifier = str(ligne["id"])
    return Utilisateur(**ligne)


Connecte = Annotated[Utilisateur, Depends(utilisateur_courant)]


def avec_role(*roles: str):
    def verifier(utilisateur: Connecte) -> Utilisateur:
        if utilisateur.role not in roles:
            raise interdit()
        return utilisateur

    return Depends(verifier)


Auditeur = Annotated[Utilisateur, avec_role(AUDITEUR)]
Chef = Annotated[Utilisateur, avec_role(CHEF)]
Audite = Annotated[Utilisateur, avec_role(AUDITE)]
Equipe = Annotated[Utilisateur, avec_role(AUDITEUR, CHEF)]


def exiger_membre(cx: oracledb.Connection, utilisateur: Utilisateur, mission_id: int) -> None:
    if not missions_repo.est_membre(cx, mission_id, utilisateur.id):
        raise interdit("Vous ne faites pas partie de cette mission.")
