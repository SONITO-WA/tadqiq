import hashlib

from conftest import PDF


def test_empreinte_calculee_au_depot(mission):
    preuve = mission.deposer()
    assert preuve["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert preuve["reference"] == "P-01"


def test_une_preuve_alteree_est_detectee(mission, proprietaire, clients):
    preuve = mission.deposer()
    url = f"/api/preuves/{preuve['id']}/verification"
    assert clients["auditeur"].post(url).json()["identique"] is True
    with proprietaire.cursor() as curseur:
        curseur.execute("update preuve set contenu = utl_raw.cast_to_raw('%PDF-modifie') where id = :i",
                        i=preuve["id"])
    proprietaire.commit()
    assert clients["auditeur"].post(url).json()["identique"] is False


def test_le_type_vient_du_contenu(mission, clients):
    reponse = clients["auditeur"].post(f"/api/missions/{mission.id}/preuves",
                                       files={"fichier": ("photo.png", b"<html><script>x</script>")})
    assert reponse.status_code == 415
    assert mission.dossier()["preuves"] == []


def test_dix_mega_octets_au_plus(mission, clients):
    url = f"/api/missions/{mission.id}/preuves"
    limite = 10 * 1024 * 1024
    juste = clients["auditeur"].post(url, files={"fichier": ("a.pdf", PDF + b"0" * (limite - len(PDF)))})
    trop = clients["auditeur"].post(url, files={"fichier": ("b.pdf", PDF + b"0" * limite)})
    assert (juste.status_code, trop.status_code) == (201, 413)
