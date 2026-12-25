-- Moindre privilège : le compte de l'application ne reçoit que ce que l'application fait.
grant select on utilisateur to &app_user
/
grant select, insert, delete on session_utilisateur to &app_user
/
grant select, insert, update (dernier_numero_preuve, dernier_numero_constat, dernier_numero_recommandation) on mission to &app_user
/
grant select, insert on mission_membre to &app_user
/
grant select on controle to &app_user
/
grant select on regle_conflit to &app_user
/
grant select, insert, update (resultat, commentaire, evalue_par, evalue_le) on mission_controle to &app_user
/
grant select, insert on preuve to &app_user
/
grant select, insert on mission_controle_preuve to &app_user
/
grant select on constat to &app_user
/
grant insert (mission_id, mission_controle_id, numero, statut, titre, fait, critere, cause, risque, probabilite, impact, auteur_id) on constat to &app_user
/
grant update (mission_controle_id, statut, titre, fait, critere, cause, risque, probabilite, impact, auteur_id, valideur_id, valide_le, motif_rejet) on constat to &app_user
/
grant select, insert, delete on constat_preuve to &app_user
/
grant select, insert on remarque to &app_user
/
grant select, insert, delete, update (texte, responsable_id, echeance, etat, motif_renvoi) on recommandation to &app_user
/
grant select, insert on recommandation_preuve to &app_user
/
grant select, insert on import_erp to &app_user
/
grant select, insert on droit_erp to &app_user
/
grant select on conflit to &app_user
/
grant select, insert, update on outbox to &app_user
/
grant select, insert on rapport to &app_user
/
grant select on journal_audit to &app_user
/
grant select on v_constat to &app_user
/
grant select on v_a_traiter to &app_user
/
grant execute on pkg_risque to &app_user
/
grant execute on pkg_sod to &app_user
/
grant execute on reference_de to &app_user
/
