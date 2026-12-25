-- nb_preuves n'est écrit que par ce trigger : le compte applicatif n'a aucun droit sur la colonne.
create or replace trigger tr_constat_preuve_compte
after insert or delete on constat_preuve
for each row
begin
  if inserting then
    update constat set nb_preuves = nb_preuves + 1 where id = :new.constat_id;
  else
    update constat set nb_preuves = nb_preuves - 1 where id = :old.constat_id;
  end if;
end;
/
create or replace trigger tr_constat_fige
before update on constat
for each row
begin
  if :old.statut in ('VALIDE','REJETE') then
    raise_application_error(-20002, 'Un constat validé ou rejeté ne se modifie plus.');
  end if;
  if :old.statut = 'EN_RELECTURE' and (
       updating('titre') or updating('fait') or updating('critere') or updating('cause')
       or updating('risque') or updating('probabilite') or updating('impact')
       or updating('nb_preuves') or updating('mission_controle_id')) then
    raise_application_error(-20002, 'Un constat en relecture ne se modifie pas.');
  end if;
end;
/
create or replace package pkg_journal as
  procedure tracer(p_table in varchar2, p_cle in number, p_action in varchar2,
                   p_avant in clob, p_apres in clob);
end pkg_journal;
/
create or replace package body pkg_journal as
  procedure tracer(p_table in varchar2, p_cle in number, p_action in varchar2,
                   p_avant in clob, p_apres in clob) is
  begin
    insert into journal_audit (utilisateur_id, table_cible, cle, action, avant, apres)
    values (to_number(sys_context('userenv', 'client_identifier')), p_table, p_cle, p_action, p_avant, p_apres);
  end tracer;
end pkg_journal;
/
create or replace trigger tr_journal_evaluation
after insert or update or delete on mission_controle
for each row
declare
  v_avant clob;
  v_apres clob;
begin
  if not inserting then
    select json_object('resultat' value :old.resultat, 'commentaire' value :old.commentaire returning clob)
      into v_avant from dual;
  end if;
  if not deleting then
    select json_object('resultat' value :new.resultat, 'commentaire' value :new.commentaire returning clob)
      into v_apres from dual;
  end if;
  pkg_journal.tracer('mission_controle', nvl(:new.id, :old.id),
    case when inserting then 'CREATION' when updating then 'MODIFICATION' else 'SUPPRESSION' end,
    v_avant, v_apres);
end;
/
create or replace trigger tr_journal_preuve
after insert or update or delete on preuve
for each row
declare
  v_avant clob;
  v_apres clob;
begin
  if not inserting then
    select json_object('nom_fichier' value :old.nom_fichier, 'sha256' value :old.sha256 returning clob)
      into v_avant from dual;
  end if;
  if not deleting then
    select json_object('nom_fichier' value :new.nom_fichier, 'sha256' value :new.sha256 returning clob)
      into v_apres from dual;
  end if;
  pkg_journal.tracer('preuve', nvl(:new.id, :old.id),
    case when inserting then 'CREATION' when updating then 'MODIFICATION' else 'SUPPRESSION' end,
    v_avant, v_apres);
end;
/
create or replace trigger tr_journal_constat
after insert or update or delete on constat
for each row
declare
  v_avant clob;
  v_apres clob;
begin
  if not inserting then
    select json_object('statut' value :old.statut, 'titre' value :old.titre, 'fait' value :old.fait,
             'critere' value :old.critere, 'cause' value :old.cause, 'risque' value :old.risque,
             'probabilite' value :old.probabilite, 'impact' value :old.impact,
             'nb_preuves' value :old.nb_preuves returning clob)
      into v_avant from dual;
  end if;
  if not deleting then
    select json_object('statut' value :new.statut, 'titre' value :new.titre, 'fait' value :new.fait,
             'critere' value :new.critere, 'cause' value :new.cause, 'risque' value :new.risque,
             'probabilite' value :new.probabilite, 'impact' value :new.impact,
             'nb_preuves' value :new.nb_preuves returning clob)
      into v_apres from dual;
  end if;
  pkg_journal.tracer('constat', nvl(:new.id, :old.id),
    case when inserting then 'CREATION' when updating then 'MODIFICATION' else 'SUPPRESSION' end,
    v_avant, v_apres);
end;
/
create or replace trigger tr_journal_recommandation
after insert or update or delete on recommandation
for each row
declare
  v_avant clob;
  v_apres clob;
begin
  if not inserting then
    select json_object('etat' value :old.etat, 'texte' value :old.texte,
             'responsable_id' value :old.responsable_id,
             'echeance' value to_char(:old.echeance, 'YYYY-MM-DD') returning clob)
      into v_avant from dual;
  end if;
  if not deleting then
    select json_object('etat' value :new.etat, 'texte' value :new.texte,
             'responsable_id' value :new.responsable_id,
             'echeance' value to_char(:new.echeance, 'YYYY-MM-DD') returning clob)
      into v_apres from dual;
  end if;
  pkg_journal.tracer('recommandation', nvl(:new.id, :old.id),
    case when inserting then 'CREATION' when updating then 'MODIFICATION' else 'SUPPRESSION' end,
    v_avant, v_apres);
end;
/
create or replace trigger tr_journal_ajout_seul
before update or delete on journal_audit
begin
  raise_application_error(-20001, 'Le journal d''audit est en ajout seul.');
end;
/
