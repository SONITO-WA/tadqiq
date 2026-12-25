"""De la preuve au rapport, en passant par tous les rôles."""

import datetime as dt
import io

from conftest import PDF
from pypdf import PdfReader

from tadqiq.db import reserve
from tadqiq.worker import traiter_suivante


def produire_les_rapports():
    with reserve().acquire() as cx:
        while traiter_suivante(cx, "worker-de-test"):
            pass


def test_de_la_preuve_au_rapport(mission, clients, comptes):
    chef, auditeur, audite = clients["chef"], clients["auditeur"], clients["audite"]

    importe = mission.importer().json()
    assert importe["nb_conflits"] == 7
    proposes = mission.dossier()["constats"]
    assert {c["statut"] for c in proposes} == {"PROPOSE"}
    assert all(c["preuve_ids"] for c in proposes)
    controle = next(e for e in mission.dossier()["evaluations"] if e["reference"] == "C-07")
    assert controle["preuve_ids"], "l'export importé justifie aussi le contrôle"

    constat_id = proposes[0]["id"]
    url = f"/api/constats/{constat_id}"
    assert auditeur.post(f"{url}/acceptation").status_code == 204
    assert auditeur.post(f"/api/constats/{proposes[1]['id']}/rejet",
                         json={"motif": "Compensé par un contrôle manuel."}).status_code == 204

    incomplet = auditeur.post(f"{url}/soumission")
    assert {e["champ"] for e in incomplet.json()["erreurs"]} == {"cause", "mission_controle_id"}

    auditeur.put(f"/api/evaluations/{mission.separation}",
                 json={"resultat": "NON_CONFORME", "commentaire": "Cumuls constatés."})
    constat = auditeur.get(url).json()
    saisie = {cle: constat[cle] for cle in
              ("mission_controle_id", "titre", "fait", "critere", "risque", "probabilite", "impact")}
    recommandation = constat["recommandations"][0]
    saisie |= {
        "cause": "Les rôles ont été attribués sans revue.",
        "preuve_ids": [p["id"] for p in constat["preuves"]],
        "recommandations": [{"id": recommandation["id"], "texte": recommandation["texte"],
                             "responsable_id": comptes["audite@demo.test"].id,
                             "echeance": str(dt.date.today() + dt.timedelta(days=15))}],
    }
    assert auditeur.put(url, json=saisie).status_code == 204
    assert auditeur.post(f"{url}/soumission").status_code == 204
    assert auditeur.put(url, json=saisie).status_code == 409

    assert chef.post(f"{url}/renvoi", json={"remarque": "Précisez la cause."}).status_code == 204
    assert auditeur.get(url).json()["remarques"][0]["texte"] == "Précisez la cause."
    assert auditeur.post(f"{url}/soumission").status_code == 204
    assert chef.post(f"{url}/validation").status_code == 204

    mienne = next(r for r in audite.get("/api/mes-recommandations").json() if r["constat_id"] == constat_id)
    reco = f"/api/recommandations/{mienne['id']}"
    assert audite.post(f"{reco}/demarrage").status_code == 204
    assert audite.post(f"{reco}/realisation", files={"fichier": ("fait.pdf", PDF)}).status_code == 204
    assert auditeur.post(f"{reco}/renvoi", json={"motif": "La capture manque."}).status_code == 204
    assert audite.post(f"{reco}/realisation", files={"fichier": ("fait2.pdf", PDF)}).status_code == 204
    assert auditeur.post(f"{reco}/cloture").status_code == 204

    assert chef.post(f"/api/missions/{mission.id}/rapports").status_code == 202
    assert chef.post(f"/api/missions/{mission.id}/rapports").status_code == 409
    produire_les_rapports()
    demande = chef.get(f"/api/missions/{mission.id}/rapports").json()[0]
    assert demande["statut"] == "TERMINE"
    pdf = chef.get(f"/api/rapports/{demande['rapport_id']}/pdf")
    texte = "".join(page.extract_text() for page in PdfReader(io.BytesIO(pdf.content)).pages)
    preuve = next(p for p in mission.dossier()["preuves"] if p["reference"] == importe["preuve_reference"])
    for attendu in (constat["reference"], mienne["reference"], "C-07", preuve["reference"], preuve["sha256"][:40]):
        assert attendu in texte
    # Un seul constat validé : les propositions non traitées ne sortent pas.
    assert proposes[2]["titre"] not in texte


def test_sans_constat_valide_pas_de_rapport(mission, clients):
    mission.constat_soumis()
    assert clients["chef"].post(f"/api/missions/{mission.id}/rapports").status_code == 409


def test_texte_qui_ressemble_a_du_balisage(mission, clients):
    constat_id = mission.constat_soumis()
    clients["chef"].post(f"/api/constats/{constat_id}/renvoi", json={"remarque": "À revoir."})
    piege = "L'écran <b>affiche</b> & <a href='x'> 'tout'; drop table constat;--" + " mot" * 900
    saisie = mission.saisie(mission.dossier()["preuves"][0]["id"], fait=piege)
    recommandation = clients["auditeur"].get(f"/api/constats/{constat_id}").json()["recommandations"][0]
    saisie["recommandations"][0]["id"] = recommandation["id"]
    assert clients["auditeur"].put(f"/api/constats/{constat_id}", json=saisie).status_code == 204
    assert clients["auditeur"].post(f"/api/constats/{constat_id}/soumission").status_code == 204
    assert clients["chef"].post(f"/api/constats/{constat_id}/validation").status_code == 204
    assert clients["chef"].post(f"/api/missions/{mission.id}/rapports").status_code == 202
    produire_les_rapports()
    assert clients["chef"].get(f"/api/missions/{mission.id}/rapports").json()[0]["statut"] == "TERMINE"
