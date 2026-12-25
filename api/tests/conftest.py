"""Les tests tournent sur les comptes TADQIQ_TEST, vidés au début de chaque exécution.

Préparation, une fois : python -m tadqiq.installer --test
"""

import datetime as dt
import os
import secrets
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
os.environ["TADQIQ_ENV"] = str(RACINE / ".env.test")

import oracledb  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from tadqiq.config import charger  # noqa: E402
from tadqiq.db import reserve  # noqa: E402
from tadqiq.demo import COMPTES, creer_comptes  # noqa: E402
from tadqiq.main import application  # noqa: E402
from tadqiq.migrer import migrer  # noqa: E402

MOT_DE_PASSE = "Test-" + secrets.token_hex(8)
PDF = b"%PDF-1.4\n% preuve de test\n%%EOF\n"
CSV_DEMO = (RACINE / "donnees" / "droits-erp-demo.csv").read_bytes()


def _vider(cx: oracledb.Connection) -> None:
    curseur = cx.cursor()
    curseur.execute(
        "select object_type, object_name from user_objects "
        "where object_type in ('TABLE','VIEW','PACKAGE','FUNCTION') and object_name not like 'BIN$%'"
    )
    for genre, nom in curseur.fetchall():
        suite = " cascade constraints purge" if genre == "TABLE" else ""
        curseur.execute(f'drop {genre} "{nom}"{suite}')


@pytest.fixture(scope="session")
def configuration():
    configuration = charger()
    # Garde-fou : ces tests effacent le schéma.
    assert configuration.proprietaire.upper().endswith("_TEST"), "Les tests exigent un schéma *_TEST."
    with oracledb.connect(user=configuration.proprietaire, password=configuration.proprietaire_mdp,
                          dsn=configuration.dsn) as cx:
        _vider(cx)
    migrer(configuration)
    return configuration


@pytest.fixture(scope="session")
def comptes(configuration):
    return creer_comptes(MOT_DE_PASSE)


@pytest.fixture()
def cx(comptes):
    """Connexion avec le compte de l'application, donc avec ses seuls droits."""
    with reserve().acquire() as connexion:
        yield connexion
        connexion.rollback()


@pytest.fixture()
def proprietaire(configuration):
    with oracledb.connect(user=configuration.proprietaire, password=configuration.proprietaire_mdp,
                          dsn=configuration.dsn) as connexion:
        yield connexion
        connexion.rollback()


def client_connecte(courriel: str) -> TestClient:
    client = TestClient(application)
    reponse = client.post("/api/connexion", json={"courriel": courriel, "mot_de_passe": MOT_DE_PASSE})
    assert reponse.status_code == 200, reponse.text
    return client


@pytest.fixture(scope="session")
def clients(comptes):
    courts = ("chef", "auditeur", "auditrice", "audite", "audite2")
    return {court: client_connecte(courriel) for court, (courriel, _, _) in zip(courts, COMPTES, strict=True)}


class Mission:
    """Une mission neuve : chef + un auditeur (l'auditrice n'en fait pas partie)."""

    def __init__(self, clients, comptes):
        self.clients, self.comptes = clients, comptes
        controles = {c["reference"]: c["id"] for c in clients["chef"].get("/api/controles").json()}
        reponse = clients["chef"].post("/api/missions", json={
            "intitule": "Mission de test", "perimetre": "Données fictives.",
            "date_debut": str(dt.date.today()), "date_fin": str(dt.date.today()),
            "auditeur_ids": [comptes["auditeur@demo.test"].id],
            "controle_ids": [controles["C-05"], controles["C-07"]],
        })
        assert reponse.status_code == 201, reponse.text
        self.id = reponse.json()["id"]
        evaluations = {e["reference"]: e["id"] for e in self.dossier()["evaluations"]}
        self.restauration, self.separation = evaluations["C-05"], evaluations["C-07"]

    def dossier(self) -> dict:
        return self.clients["chef"].get(f"/api/missions/{self.id}").json()

    def deposer(self, nom="entretien.pdf", contenu=PDF) -> dict:
        reponse = self.clients["auditeur"].post(f"/api/missions/{self.id}/preuves",
                                                files={"fichier": (nom, contenu)})
        assert reponse.status_code == 201, reponse.text
        return reponse.json()

    def importer(self, contenu=CSV_DEMO, nom="droits.csv"):
        return self.clients["auditeur"].post(
            f"/api/missions/{self.id}/imports-erp",
            data={"mission_controle_id": self.separation}, files={"fichier": (nom, contenu)})

    def saisie(self, preuve_id: int, **remplacements) -> dict:
        saisie = {
            "mission_controle_id": self.restauration,
            "titre": "Restauration jamais essayée",
            "preuve_ids": [preuve_id],
            "fait": "Aucun essai.", "critere": "Un essai par an.", "cause": "Personne n'en est chargé.",
            "risque": "Données perdues.", "probabilite": 2, "impact": 4,
            "recommandations": [{
                "texte": "Essayer la restauration.",
                "responsable_id": self.comptes["audite@demo.test"].id,
                "echeance": str(dt.date.today() + dt.timedelta(days=30)),
            }],
        }
        return saisie | remplacements

    def constat_soumis(self) -> int:
        auditeur = self.clients["auditeur"]
        auditeur.put(f"/api/evaluations/{self.restauration}",
                     json={"resultat": "NON_CONFORME", "commentaire": "Aucun essai."})
        preuve = self.deposer()
        cree = auditeur.post(f"/api/missions/{self.id}/constats", json=self.saisie(preuve["id"]))
        assert cree.status_code == 201, cree.text
        constat_id = cree.json()["id"]
        assert auditeur.post(f"/api/constats/{constat_id}/soumission").status_code == 204
        return constat_id


@pytest.fixture()
def mission(clients, comptes):
    return Mission(clients, comptes)
