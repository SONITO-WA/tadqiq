"""Un fichier invalide ne doit rien laisser derrière lui, et l'erreur doit dire où regarder."""

import pytest

ENTETE = "identifiant;nom;service;role;permission\n"
LIGNE = "a.test;A Test;Achats;CAISSE;ENCAISSEMENT_SAISIR\n"


def messages(reponse) -> list[str]:
    return [erreur["message"] for erreur in reponse.json()["erreurs"]]


def test_colonne_vide_a_la_ligne_42(mission):
    contenu = ENTETE + LIGNE * 40 + "b.test;B Test;Achats;;PAIEMENT_VALIDER\n"
    reponse = mission.importer(contenu.encode())
    assert reponse.status_code == 422
    assert messages(reponse) == ["Ligne 42 : la colonne `role` est vide."]
    assert mission.dossier()["preuves"] == []


@pytest.mark.parametrize(("contenu", "attendu"), [
    (b"identifiant;nom;service;role\na;b;c;d\n", "Ligne 1 : la colonne `permission` est absente."),
    ((ENTETE + "a;b;c\n").encode(), "Ligne 2 : 3 valeurs au lieu de 5."),
    ((ENTETE + LIGNE).encode() + "é;é;é;é;é\n".encode("latin-1"), "Ligne 3 : le texte n'est pas en UTF-8"),
])
def test_fichiers_invalides(mission, contenu, attendu):
    reponse = mission.importer(contenu)
    assert reponse.status_code == 422, reponse.text
    assert attendu in " ".join(messages(reponse))
    assert mission.dossier()["preuves"] == []


def test_entete_seul(mission):
    reponse = mission.importer(ENTETE.encode())
    assert reponse.status_code == 422 and "aucun droit" in reponse.json()["message"]


def test_un_pdf_renomme_en_csv_est_refuse(mission):
    reponse = mission.importer(b"%PDF-1.4\n;;\n")
    assert reponse.status_code == 422 and "CSV" in reponse.json()["message"]


def test_virgules_et_casse(mission):
    contenu = ("identifiant,nom,service,role,permission\n"
               "A.Test,A,Achats,R1,fournisseur_creer\na.test,A,Achats,R2,Paiement_Valider\n")
    resultat = mission.importer(contenu.encode()).json()
    assert (resultat["nb_utilisateurs"], resultat["nb_conflits"], resultat["nb_constats"]) == (1, 1, 1)


def test_aucun_conflit(mission):
    resultat = mission.importer((ENTETE + LIGNE).encode()).json()
    assert (resultat["nb_conflits"], resultat["nb_constats"]) == (0, 0)
    assert len(mission.dossier()["preuves"]) == 1


def test_le_controle_doit_etre_de_separation_des_taches(mission):
    mission.separation = mission.restauration
    assert mission.importer().status_code == 422
