"""Ce que la base garantit, même si l'API a un défaut."""

import oracledb
import pytest

NIVEAUX = {1: "FAIBLE", 2: "FAIBLE", 3: "FAIBLE", 4: "MOYEN", 6: "MOYEN", 8: "ELEVE", 9: "ELEVE",
           12: "CRITIQUE", 16: "CRITIQUE"}


def erreur_oracle(action) -> str:
    with pytest.raises(oracledb.DatabaseError) as echec:
        action()
    return str(echec.value)


@pytest.mark.parametrize("probabilite", [1, 2, 3, 4])
@pytest.mark.parametrize("impact", [1, 2, 3, 4])
def test_cotation_des_16_combinaisons(cx, probabilite, impact):
    with cx.cursor() as curseur:
        curseur.execute("select pkg_risque.score(:p, :i), pkg_risque.niveau(pkg_risque.score(:p, :i)) from dual",
                        p=probabilite, i=impact)
        score, niveau = curseur.fetchone()
    assert (score, niveau) == (probabilite * impact, NIVEAUX[probabilite * impact])


def test_cotation_hors_bornes(cx):
    message = erreur_oracle(lambda: cx.cursor().execute("select pkg_risque.score(5, 1) from dual").fetchone())
    assert "ORA-20005" in message


def inserer_constat(cx, mission, numero=900):
    cx.cursor().execute(
        "insert into constat (mission_id, mission_controle_id, numero, statut, titre) "
        "values (:m, :e, :n, 'BROUILLON', 'sans preuve')",
        m=mission.id, e=mission.restauration, n=numero)


def test_un_constat_sans_preuve_est_refuse_au_commit(cx, mission):
    inserer_constat(cx, mission)
    assert "CK_CONSTAT_PREUVE" in erreur_oracle(cx.commit)


def test_le_compte_applicatif_ne_peut_pas_mentir_sur_le_nombre_de_preuves(cx, mission):
    action = lambda: cx.cursor().execute(  # noqa: E731
        "insert into constat (mission_id, mission_controle_id, numero, statut, titre, nb_preuves) "
        "values (:m, :e, 901, 'BROUILLON', 'triche', 1)", m=mission.id, e=mission.restauration)
    assert "ORA-01031" in erreur_oracle(action) or "ORA-41900" in erreur_oracle(action)


def test_retirer_la_derniere_preuve_est_refuse(cx, mission):
    constat_id = mission.constat_soumis()
    mission.clients["chef"].post(f"/api/constats/{constat_id}/renvoi", json={"remarque": "À revoir."})
    cx.cursor().execute("delete from constat_preuve where constat_id = :c", c=constat_id)
    assert "CK_CONSTAT_PREUVE" in erreur_oracle(cx.commit)


def test_une_preuve_d_une_autre_mission_est_refusee(cx, mission, clients, comptes):
    autre = type(mission)(clients, comptes)
    preuve = autre.deposer()
    constat_id = mission.constat_soumis()
    mission.clients["chef"].post(f"/api/constats/{constat_id}/renvoi", json={"remarque": "À revoir."})
    message = erreur_oracle(lambda: cx.cursor().execute(
        "insert into constat_preuve (mission_id, constat_id, preuve_id) values (:m, :c, :p)",
        m=mission.id, c=constat_id, p=preuve["id"]))
    assert "ORA-02291" in message


def test_l_auteur_ne_peut_pas_valider_meme_en_sql(cx, mission, comptes):
    constat_id = mission.constat_soumis()
    message = erreur_oracle(lambda: cx.cursor().execute(
        "update constat set statut = 'VALIDE', valideur_id = auteur_id, valide_le = sysdate where id = :c",
        c=constat_id))
    assert "CK_CONSTAT_AUTEUR" in message


def test_un_constat_valide_est_fige(cx, mission):
    constat_id = mission.constat_soumis()
    assert mission.clients["chef"].post(f"/api/constats/{constat_id}/validation").status_code == 204
    message = erreur_oracle(lambda: cx.cursor().execute(
        "update constat set titre = 'réécrit' where id = :c", c=constat_id))
    assert "ORA-20002" in message


def test_le_journal_est_en_ajout_seul(cx, proprietaire, mission):
    mission.deposer()
    assert "ORA-" in erreur_oracle(lambda: cx.cursor().execute("delete from journal_audit"))
    message = erreur_oracle(lambda: proprietaire.cursor().execute("update journal_audit set action = 'X'"))
    assert "ORA-20001" in message


def test_le_journal_nomme_la_personne(cx, mission, comptes):
    preuve = mission.deposer()
    with cx.cursor() as curseur:
        curseur.execute("select utilisateur_id from journal_audit where table_cible = 'preuve' and cle = :c",
                        c=preuve["id"])
        assert curseur.fetchone()[0] == comptes["auditeur@demo.test"].id


def test_detection_du_jeu_de_demonstration(cx, mission):
    resultat = mission.importer().json()
    assert (resultat["nb_utilisateurs"], resultat["nb_conflits"], resultat["nb_constats"]) == (60, 7, 6)
    with cx.cursor() as curseur:
        curseur.execute(
            "select r.reference, k.identifiant from conflit k join regle_conflit r on r.id = k.regle_id "
            "where k.import_id = :i order by 1, 2", i=resultat["import_id"])
        assert curseur.fetchall() == [
            ("S-01", "n.wakrim"), ("S-01", "y.jabri"), ("S-02", "i.oubella"), ("S-03", "z.lahcen"),
            ("S-05", "l.naciri"), ("S-07", "o.elfassi"), ("S-08", "h.idbella"),
        ]


def test_relancer_la_detection_ne_double_rien(cx, mission):
    import_id = mission.importer().json()["import_id"]
    with cx.cursor() as curseur:
        conflits, constats = curseur.var(int), curseur.var(int)
        curseur.callproc("pkg_sod.detecter", [import_id, mission.separation, conflits, constats])
        assert (conflits.getvalue(), constats.getvalue()) == (7, 6)
    cx.commit()
    assert len(mission.dossier()["constats"]) == 6


def test_import_introuvable(cx):
    with cx.cursor() as curseur:
        conflits, constats = curseur.var(int), curseur.var(int)
        assert "ORA-20003" in erreur_oracle(
            lambda: curseur.callproc("pkg_sod.detecter", [-1, -1, conflits, constats]))


def test_exception_nommee_en_pl_sql(proprietaire):
    with proprietaire.cursor() as curseur:
        attrapee = curseur.var(str)
        curseur.execute(
            """declare n1 number; n2 number; begin
                 pkg_sod.detecter(-1, -1, n1, n2);
               exception when pkg_erreurs.e_import_introuvable then :r := 'attrapée';
               end;""", r=attrapee)
        assert attrapee.getvalue() == "attrapée"
