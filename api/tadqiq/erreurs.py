"""Erreurs métier et leur traduction en réponses HTTP."""

import logging
import re

import oracledb
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

journal = logging.getLogger("tadqiq")


class ErreurMetier(Exception):
    def __init__(self, statut: int, message: str, erreurs: list[dict] | None = None):
        super().__init__(message)
        self.statut = statut
        self.message = message
        self.erreurs = erreurs or []


def introuvable(objet: str) -> ErreurMetier:
    return ErreurMetier(404, f"{objet} introuvable.")


def interdit(message: str = "Votre rôle ne permet pas cette action.") -> ErreurMetier:
    return ErreurMetier(403, message)


def conflit(message: str) -> ErreurMetier:
    return ErreurMetier(409, message)


def invalide(message: str, erreurs: list[dict] | None = None) -> ErreurMetier:
    return ErreurMetier(422, message, erreurs)


CONTRAINTES = {
    "CK_CONSTAT_PREUVE": "Un constat doit garder au moins une preuve.",
    "CK_CONSTAT_AUTEUR": "L'auteur d'un constat ne peut pas le valider.",
    "CK_EVALUATION_COMMENTAIRE": "Un commentaire est obligatoire pour ce résultat.",
    "UQ_OUTBOX_DEMANDE_ACTIVE": "Un rapport est déjà en préparation pour cette mission.",
}

VALIDATIONS = {
    "missing": "est obligatoire",
    "string_too_short": "est obligatoire",
    "string_too_long": "est trop long",
    "too_short": "doit contenir au moins un élément",
    "greater_than_equal": "est trop petit",
    "less_than_equal": "est trop grand",
}


def _reponse(statut: int, message: str, erreurs: list[dict] | None = None) -> JSONResponse:
    return JSONResponse({"message": message, "erreurs": erreurs or []}, status_code=statut)


def _metier(_requete: Request, erreur: ErreurMetier) -> JSONResponse:
    return _reponse(erreur.statut, erreur.message, erreur.erreurs)


def _validation(_requete: Request, erreur: RequestValidationError) -> JSONResponse:
    erreurs = []
    for detail in erreur.errors():
        champ = ".".join(str(partie) for partie in detail["loc"][1:]) or "requête"
        raison = VALIDATIONS.get(detail["type"], "n'est pas valide")
        erreurs.append({"champ": champ, "message": f"Le champ « {champ} » {raison}."})
    return _reponse(422, erreurs[0]["message"], erreurs)


def _oracle(_requete: Request, erreur: oracledb.DatabaseError) -> JSONResponse:
    texte = str(erreur)
    for contrainte, message in CONTRAINTES.items():
        if contrainte in texte.upper():
            return _reponse(409, message)
    # Les codes -20000 à -20999 sont les exceptions métier levées en PL/SQL.
    metier = re.search(r"ORA-20\d{3}: ([^\n]+)", texte)
    if metier:
        return _reponse(409, metier.group(1))
    journal.error("Erreur Oracle : %s", texte)
    return _reponse(500, "La base de données a refusé l'opération. Le détail est dans le journal du serveur.")


def brancher(application: FastAPI) -> None:
    application.add_exception_handler(ErreurMetier, _metier)
    application.add_exception_handler(RequestValidationError, _validation)
    application.add_exception_handler(oracledb.DatabaseError, _oracle)
