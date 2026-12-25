"""Formes des requêtes. Les longueurs maximales sont celles des colonnes Oracle."""

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Court = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
TresLong = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Note = Annotated[int, Field(ge=1, le=4)]


class Requete(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Connexion(Requete):
    courriel: Court
    mot_de_passe: Annotated[str, Field(min_length=1, max_length=200)]


class NouvelleMission(Requete):
    intitule: Court
    perimetre: Long
    date_debut: dt.date
    date_fin: dt.date
    auditeur_ids: Annotated[list[int], Field(min_length=1)]
    controle_ids: Annotated[list[int], Field(min_length=1)]


class Evaluation(Requete):
    resultat: Literal["CONFORME", "PARTIEL", "NON_CONFORME", "NON_APPLICABLE"]
    commentaire: Annotated[str, Field(max_length=2000)] | None = None


class PreuveJointe(Requete):
    preuve_id: int


class SaisieRecommandation(Requete):
    id: int | None = None
    texte: Long
    responsable_id: int | None = None
    echeance: dt.date | None = None


class SaisieConstat(Requete):
    mission_controle_id: int
    titre: Court
    preuve_ids: list[int]
    fait: TresLong | None = None
    critere: Long | None = None
    cause: Long | None = None
    risque: Long | None = None
    probabilite: Note | None = None
    impact: Note | None = None
    recommandations: list[SaisieRecommandation] = []


class Motif(Requete):
    motif: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class Remarque(Requete):
    remarque: Long
