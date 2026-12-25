from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, File, Form, Response, UploadFile

from ..acces import Auditeur, Connecte, Connexion
from ..repositories import preuves as preuves_repo
from ..services import imports_erp, preuves

routeur = APIRouter()

Fichier = Annotated[UploadFile, File()]


def lire_fichier(fichier: UploadFile) -> bytes:
    # Un octet de plus que la limite suffit à savoir qu'elle est dépassée.
    return fichier.file.read(preuves.TAILLE_MAX + 1)


@routeur.post("/missions/{mission_id}/preuves", status_code=201)
def deposer(mission_id: int, fichier: Fichier, auditeur: Auditeur, cx: Connexion):
    return preuves.deposer(cx, mission_id, auditeur, fichier.filename or "preuve", lire_fichier(fichier))


@routeur.get("/preuves/{preuve_id}/contenu")
def contenu(preuve_id: int, utilisateur: Connecte, cx: Connexion):
    preuve = preuves.accessible(cx, preuve_id, utilisateur)
    disposition = "attachment" if preuve["type_mime"] == "text/csv" else "inline"
    return Response(
        preuves_repo.contenu(cx, preuve_id),
        media_type=preuve["type_mime"],
        headers={
            "Content-Disposition": f"{disposition}; filename*=UTF-8''{quote(preuve['nom_fichier'])}",
            "X-Content-Type-Options": "nosniff",
        },
    )


@routeur.post("/preuves/{preuve_id}/verification")
def verification(preuve_id: int, utilisateur: Connecte, cx: Connexion):
    return preuves.verifier_empreinte(cx, preuve_id, utilisateur)


@routeur.post("/missions/{mission_id}/imports-erp", status_code=201)
def importer(mission_id: int, fichier: Fichier, mission_controle_id: Annotated[int, Form()],
             auditeur: Auditeur, cx: Connexion):
    return imports_erp.importer(cx, mission_id, mission_controle_id, auditeur,
                                fichier.filename or "droits.csv", lire_fichier(fichier))
