create or replace package pkg_sod as
  -- Ne valide pas la transaction : l'appelant enregistre preuve, droits et propositions d'un bloc.
  procedure detecter(p_import_id in number, p_mission_controle_id in number,
                     p_nb_conflits out number, p_nb_constats out number);
end pkg_sod;
/
create or replace package body pkg_sod as

  procedure detecter(p_import_id in number, p_mission_controle_id in number,
                     p_nb_conflits out number, p_nb_constats out number) is
    cursor c_regles is
      select * from regle_conflit where active = 1 order by reference;

    cursor c_conflits(p_permission_a varchar2, p_permission_b varchar2) is
      select a.identifiant, min(a.nom) as nom, min(a.ligne) as ligne_a, min(b.ligne) as ligne_b
        from droit_erp a
        join droit_erp b on b.import_id = a.import_id and b.identifiant = a.identifiant
       where a.import_id = p_import_id
         and a.permission = p_permission_a
         and b.permission = p_permission_b
       group by a.identifiant
       order by a.identifiant;

    type t_conflits is table of c_conflits%rowtype;
    v_conflits t_conflits;
    v_mission_id import_erp.mission_id%type;
    v_preuve_id import_erp.preuve_id%type;
    v_adapte number;

    function description_du_fait(p_regle regle_conflit%rowtype) return varchar2 is
      v_texte varchar2(4000 char);
      v_element varchar2(200 char);
    begin
      v_texte := 'Dans l''export des droits, '
        || case v_conflits.count when 1 then '1 utilisateur cumule '
                                 else v_conflits.count || ' utilisateurs cumulent ' end
        || p_regle.permission_a || ' et ' || p_regle.permission_b || ' : ';
      for i in 1 .. v_conflits.count loop
        v_element := v_conflits(i).identifiant || ' (lignes ' || v_conflits(i).ligne_a
          || ' et ' || v_conflits(i).ligne_b || ')';
        if length(v_texte) + length(v_element) > 3900 then
          return v_texte || ' ; la suite est dans le tableau des conflits.';
        end if;
        v_texte := v_texte || case when i > 1 then ', ' end || v_element;
      end loop;
      return v_texte || '.';
    end description_du_fait;

    procedure proposer(p_regle regle_conflit%rowtype) is
      v_numero number;
      v_constat_id number;
      -- Une fonction locale ne peut pas être appelée dans un INSERT : on passe par une variable.
      v_fait varchar2(4000 char) := description_du_fait(p_regle);
    begin
      update mission set dernier_numero_constat = dernier_numero_constat + 1
       where id = v_mission_id returning dernier_numero_constat into v_numero;

      insert into constat (mission_id, mission_controle_id, numero, statut, titre, fait, critere,
                           risque, probabilite, impact)
      values (v_mission_id, p_mission_controle_id, v_numero, 'PROPOSE',
              'Cumul interdit : ' || p_regle.libelle, v_fait,
              'Une même personne ne doit pas pouvoir ' || p_regle.libelle || '.',
              p_regle.risque_type, p_regle.probabilite_defaut, p_regle.impact_defaut)
      returning id into v_constat_id;

      insert into constat_preuve (mission_id, constat_id, preuve_id)
      values (v_mission_id, v_constat_id, v_preuve_id);

      update mission set dernier_numero_recommandation = dernier_numero_recommandation + 1
       where id = v_mission_id returning dernier_numero_recommandation into v_numero;

      insert into recommandation (mission_id, constat_id, numero, texte)
      values (v_mission_id, v_constat_id, v_numero, p_regle.recommandation_type);

      for i in 1 .. v_conflits.count loop
        insert into conflit (import_id, regle_id, constat_id, identifiant, nom, ligne_a, ligne_b)
        values (p_import_id, p_regle.id, v_constat_id, v_conflits(i).identifiant, v_conflits(i).nom,
                v_conflits(i).ligne_a, v_conflits(i).ligne_b);
      end loop;
    end proposer;

  begin
    begin
      -- FOR UPDATE : deux détections simultanées du même import s'exécutent l'une après l'autre.
      select mission_id, preuve_id into v_mission_id, v_preuve_id
        from import_erp where id = p_import_id for update;
    exception
      when no_data_found then
        raise_application_error(-20003, 'Import introuvable.');
    end;

    select count(*) into v_adapte
      from mission_controle mc
      join controle c on c.id = mc.controle_id
     where mc.id = p_mission_controle_id and mc.mission_id = v_mission_id and c.separation_taches = 1;
    if v_adapte = 0 then
      raise_application_error(-20004,
        'Choisissez un contrôle de séparation des tâches retenu dans cette mission.');
    end if;

    select count(*), count(distinct constat_id) into p_nb_conflits, p_nb_constats
      from conflit where import_id = p_import_id;
    if p_nb_conflits > 0 then
      return;
    end if;

    for r in c_regles loop
      open c_conflits(r.permission_a, r.permission_b);
      fetch c_conflits bulk collect into v_conflits;
      close c_conflits;
      if v_conflits.count > 0 then
        proposer(r);
        p_nb_conflits := p_nb_conflits + v_conflits.count;
        p_nb_constats := p_nb_constats + 1;
      end if;
    end loop;
  end detecter;

end pkg_sod;
/
