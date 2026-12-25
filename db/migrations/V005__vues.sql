create or replace view v_constat as
select c.id, c.mission_id, c.mission_controle_id, c.numero, reference_de('K', c.numero) as reference,
       c.statut, c.titre, c.fait, c.critere, c.cause, c.risque, c.probabilite, c.impact,
       pkg_risque.score(c.probabilite, c.impact) as score,
       pkg_risque.niveau(pkg_risque.score(c.probabilite, c.impact)) as niveau,
       c.auteur_id, a.nom as auteur, c.valideur_id, v.nom as valideur, c.valide_le,
       c.motif_rejet, c.nb_preuves,
       m.reference as mission_reference, m.intitule as mission_intitule, m.donnees_fictives,
       ct.reference as controle_reference, ct.intitule as controle_intitule,
       mc.resultat as controle_resultat
  from constat c
  join mission m on m.id = c.mission_id
  join mission_controle mc on mc.id = c.mission_controle_id
  join controle ct on ct.id = mc.controle_id
  left join utilisateur a on a.id = c.auteur_id
  left join utilisateur v on v.id = c.valideur_id
/
create or replace view v_a_traiter as
select mm.utilisateur_id, 'PROPOSITION' as nature, c.id as objet_id, c.mission_id,
       m.reference as mission_reference, reference_de('K', c.numero) as reference, c.titre,
       cast(null as date) as echeance
  from constat c
  join mission m on m.id = c.mission_id
  join mission_membre mm on mm.mission_id = c.mission_id
  join utilisateur u on u.id = mm.utilisateur_id and u.role = 'AUDITEUR'
 where c.statut = 'PROPOSE'
union all
select c.auteur_id, 'CONSTAT_RENVOYE', c.id, c.mission_id, m.reference,
       reference_de('K', c.numero), c.titre, cast(null as date)
  from constat c
  join mission m on m.id = c.mission_id
 where c.statut = 'RENVOYE'
union all
select m.chef_id, 'CONSTAT_A_RELIRE', c.id, c.mission_id, m.reference,
       reference_de('K', c.numero), c.titre, cast(null as date)
  from constat c
  join mission m on m.id = c.mission_id
 where c.statut = 'EN_RELECTURE'
union all
select mm.utilisateur_id, 'RECOMMANDATION_A_VERIFIER', c.id, r.mission_id, m.reference,
       reference_de('R', r.numero), cast(substr(r.texte, 1, 200) as varchar2(200 char)), r.echeance
  from recommandation r
  join constat c on c.id = r.constat_id
  join mission m on m.id = r.mission_id
  join mission_membre mm on mm.mission_id = r.mission_id
  join utilisateur u on u.id = mm.utilisateur_id and u.role = 'AUDITEUR'
 where r.etat = 'REALISEE'
union all
select r.responsable_id, 'MA_RECOMMANDATION', r.id, r.mission_id, m.reference,
       reference_de('R', r.numero), cast(substr(r.texte, 1, 200) as varchar2(200 char)), r.echeance
  from recommandation r
  join constat c on c.id = r.constat_id and c.statut = 'VALIDE'
  join mission m on m.id = r.mission_id
 where r.etat in ('OUVERTE','EN_COURS')
/
