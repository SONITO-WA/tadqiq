"""Droits vérifiés sur chaque route, pour chaque rôle."""

import re

import pytest
from fastapi.testclient import TestClient

from tadqiq.main import application

ROUTES = sorted(
    (methode.upper(), re.sub(r"\{\w+\}", "999999", chemin))
    for chemin, operations in application.openapi()["paths"].items()
    for methode in operations
)


@pytest.mark.parametrize(("methode", "chemin"), [r for r in ROUTES if r[1] != "/api/connexion"])
def test_sans_session_tout_est_refuse(comptes, methode, chemin):
    assert TestClient(application).request(methode, chemin).status_code == 401


CHEF, AUDITEURS, EQUIPE, AUDITE = {"chef"}, {"auditeur"}, {"chef", "auditeur"}, {"audite"}
TOUS = {"chef", "auditeur", "audite"}

DROITS = {
    ("GET", "/api/moi"): TOUS,
    ("GET", "/api/a-traiter"): TOUS,
    ("POST", "/api/deconnexion"): TOUS,
    ("GET", "/api/controles"): EQUIPE,
    ("GET", "/api/utilisateurs"): EQUIPE,
    ("GET", "/api/missions"): EQUIPE,
    ("POST", "/api/missions"): CHEF,
    ("GET", "/api/missions/999999"): EQUIPE,
    ("PUT", "/api/evaluations/999999"): AUDITEURS,
    ("POST", "/api/evaluations/999999/preuves"): AUDITEURS,
    ("POST", "/api/missions/999999/preuves"): AUDITEURS,
    ("GET", "/api/preuves/999999/contenu"): TOUS,
    ("POST", "/api/preuves/999999/verification"): TOUS,
    ("POST", "/api/missions/999999/imports-erp"): AUDITEURS,
    ("POST", "/api/missions/999999/constats"): AUDITEURS,
    ("GET", "/api/constats/999999"): EQUIPE,
    ("PUT", "/api/constats/999999"): AUDITEURS,
    ("POST", "/api/constats/999999/acceptation"): AUDITEURS,
    ("POST", "/api/constats/999999/rejet"): AUDITEURS,
    ("POST", "/api/constats/999999/soumission"): AUDITEURS,
    ("POST", "/api/constats/999999/validation"): CHEF,
    ("POST", "/api/constats/999999/renvoi"): CHEF,
    ("GET", "/api/mes-recommandations"): AUDITE,
    ("POST", "/api/recommandations/999999/demarrage"): AUDITE,
    ("POST", "/api/recommandations/999999/realisation"): AUDITE,
    ("POST", "/api/recommandations/999999/cloture"): AUDITEURS,
    ("POST", "/api/recommandations/999999/renvoi"): AUDITEURS,
    ("GET", "/api/missions/999999/rapports"): EQUIPE,
    ("POST", "/api/missions/999999/rapports"): CHEF,
    ("GET", "/api/rapports/999999/pdf"): EQUIPE,
}


def test_chaque_route_a_une_regle():
    assert set(DROITS) == {r for r in ROUTES if r[1] != "/api/connexion"}


# Les rôles autorisés sont couverts par les tests de parcours.
REFUS = [(role, route) for route, autorises in DROITS.items() for role in sorted(TOUS - autorises)]


@pytest.mark.parametrize(("role", "route"), REFUS, ids=[f"{role} {m} {c}" for role, (m, c) in REFUS])
def test_role_refuse(clients, role, route):
    assert clients[role].request(*route).status_code == 403


def test_hors_equipe(mission, clients):
    intruse = clients["auditrice"]
    preuve = mission.deposer()
    constat_id = mission.constat_soumis()
    assert intruse.get(f"/api/missions/{mission.id}").status_code == 403
    assert intruse.get(f"/api/constats/{constat_id}").status_code == 403
    assert intruse.get(f"/api/preuves/{preuve['id']}/contenu").status_code == 403
    assert intruse.put(f"/api/evaluations/{mission.restauration}",
                       json={"resultat": "CONFORME"}).status_code == 403
    assert mission.id not in [m["id"] for m in intruse.get("/api/missions").json()]


def test_l_audite_ne_voit_que_les_siennes(mission, clients):
    constat_id = mission.constat_soumis()
    # Avant validation, la recommandation est invisible.
    avant = [r["constat_id"] for r in clients["audite"].get("/api/mes-recommandations").json()]
    assert constat_id not in avant
    clients["chef"].post(f"/api/constats/{constat_id}/validation")
    miennes = [r for r in clients["audite"].get("/api/mes-recommandations").json() if r["constat_id"] == constat_id]
    assert len(miennes) == 1
    autre = clients["audite2"]
    assert constat_id not in [r["constat_id"] for r in autre.get("/api/mes-recommandations").json()]
    assert autre.post(f"/api/recommandations/{miennes[0]['id']}/demarrage").status_code == 404


def test_mot_de_passe_faux_et_courriel_inconnu_se_ressemblent(comptes):
    client = TestClient(application)
    faux = client.post("/api/connexion", json={"courriel": "chef@demo.test", "mot_de_passe": "non"})
    inconnu = client.post("/api/connexion", json={"courriel": "personne@demo.test", "mot_de_passe": "non"})
    assert (faux.status_code, faux.json()) == (inconnu.status_code, inconnu.json()) == (401, faux.json())


def test_mot_de_passe_hache_avec_argon2(proprietaire, comptes):
    with proprietaire.cursor() as curseur:
        curseur.execute("select mot_de_passe_hash from utilisateur")
        assert all(empreinte.startswith("$argon2id$") for (empreinte,) in curseur)
