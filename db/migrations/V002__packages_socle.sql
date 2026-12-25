-- Les exceptions métier sont nommées ici ; l'API traduit leurs codes en réponses HTTP.
create or replace package pkg_erreurs as
  e_journal_en_ajout_seul exception;
  pragma exception_init(e_journal_en_ajout_seul, -20001);
  e_constat_fige exception;
  pragma exception_init(e_constat_fige, -20002);
  e_import_introuvable exception;
  pragma exception_init(e_import_introuvable, -20003);
  e_controle_inadapte exception;
  pragma exception_init(e_controle_inadapte, -20004);
  e_cotation_invalide exception;
  pragma exception_init(e_cotation_invalide, -20005);
end pkg_erreurs;
/
create or replace package pkg_risque as
  function score(p_probabilite in number, p_impact in number) return number deterministic;
  function niveau(p_score in number) return varchar2 deterministic;
end pkg_risque;
/
create or replace package body pkg_risque as
  function score(p_probabilite in number, p_impact in number) return number deterministic is
  begin
    if p_probabilite is null or p_impact is null then
      return null;
    end if;
    if p_probabilite not in (1,2,3,4) or p_impact not in (1,2,3,4) then
      raise_application_error(-20005, 'La probabilité et l''impact vont de 1 à 4.');
    end if;
    return p_probabilite * p_impact;
  end score;

  function niveau(p_score in number) return varchar2 deterministic is
  begin
    return case
      when p_score is null then null
      when p_score <= 3 then 'FAIBLE'
      when p_score <= 6 then 'MOYEN'
      when p_score <= 9 then 'ELEVE'
      else 'CRITIQUE'
    end;
  end niveau;
end pkg_risque;
/
create or replace function reference_de(p_prefixe in varchar2, p_numero in number) return varchar2 deterministic is
begin
  return p_prefixe || '-' || lpad(to_char(p_numero), greatest(2, length(to_char(p_numero))), '0');
end reference_de;
/
