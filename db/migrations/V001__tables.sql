create table utilisateur (
  id number generated always as identity primary key,
  courriel varchar2(254 char) not null constraint uq_utilisateur_courriel unique,
  nom varchar2(120 char) not null,
  mot_de_passe_hash varchar2(255 char) not null,
  role varchar2(12) not null constraint ck_utilisateur_role check (role in ('AUDITEUR','CHEF_MISSION','AUDITE')),
  actif number(1) default 1 not null constraint ck_utilisateur_actif check (actif in (0,1))
)
/
-- Seule l'empreinte du jeton est stockée : lire la table ne permet pas d'ouvrir une session.
create table session_utilisateur (
  jeton_hash char(64) primary key,
  utilisateur_id number not null references utilisateur,
  expire_le timestamp not null
)
/
create table mission (
  id number generated always as identity primary key,
  reference varchar2(12) generated always as (cast('M-' || lpad(to_char(id), greatest(2, length(to_char(id))), '0') as varchar2(12))) virtual,
  intitule varchar2(200 char) not null,
  perimetre varchar2(2000 char) not null,
  date_debut date not null,
  date_fin date not null,
  chef_id number not null references utilisateur,
  donnees_fictives number(1) default 0 not null constraint ck_mission_fictive check (donnees_fictives in (0,1)),
  dernier_numero_preuve number default 0 not null,
  dernier_numero_constat number default 0 not null,
  dernier_numero_recommandation number default 0 not null,
  constraint ck_mission_dates check (date_fin >= date_debut)
)
/
create table mission_membre (
  mission_id number not null references mission,
  utilisateur_id number not null references utilisateur,
  primary key (mission_id, utilisateur_id)
)
/
create table controle (
  id number generated always as identity primary key,
  reference varchar2(8) not null constraint uq_controle_reference unique,
  domaine varchar2(80 char) not null,
  intitule varchar2(200 char) not null,
  critere_attendu varchar2(1000 char) not null,
  separation_taches number(1) default 0 not null constraint ck_controle_sod check (separation_taches in (0,1))
)
/
create table mission_controle (
  id number generated always as identity primary key,
  mission_id number not null references mission,
  controle_id number not null references controle,
  resultat varchar2(14) default 'NON_EVALUE' not null
    constraint ck_evaluation_resultat check (resultat in ('NON_EVALUE','CONFORME','PARTIEL','NON_CONFORME','NON_APPLICABLE')),
  commentaire varchar2(2000 char),
  evalue_par number references utilisateur,
  evalue_le timestamp,
  constraint uq_mission_controle unique (mission_id, controle_id),
  constraint uq_mission_controle_mission unique (mission_id, id),
  constraint ck_evaluation_commentaire
    check (resultat in ('NON_EVALUE','CONFORME') or commentaire is not null)
)
/
create table preuve (
  id number generated always as identity primary key,
  mission_id number not null references mission,
  numero number not null,
  nom_fichier varchar2(255 char) not null,
  type_mime varchar2(40) not null
    constraint ck_preuve_type check (type_mime in ('application/pdf','image/png','image/jpeg','text/csv')),
  taille number not null constraint ck_preuve_taille check (taille between 1 and 10485760),
  sha256 char(64) not null,
  contenu blob not null,
  deposee_par number not null references utilisateur,
  deposee_le timestamp default sys_extract_utc(systimestamp) not null,
  constraint uq_preuve_numero unique (mission_id, numero),
  constraint uq_preuve_mission unique (mission_id, id)
)
/
-- mission_id est répété dans les tables de liaison pour que les clés composées
-- interdisent de relier des objets de deux missions différentes.
create table mission_controle_preuve (
  mission_id number not null,
  mission_controle_id number not null,
  preuve_id number not null,
  primary key (mission_controle_id, preuve_id),
  foreign key (mission_id, mission_controle_id) references mission_controle (mission_id, id),
  foreign key (mission_id, preuve_id) references preuve (mission_id, id)
)
/
create table constat (
  id number generated always as identity primary key,
  mission_id number not null references mission,
  mission_controle_id number not null,
  numero number not null,
  statut varchar2(12) not null
    constraint ck_constat_statut check (statut in ('PROPOSE','BROUILLON','EN_RELECTURE','RENVOYE','VALIDE','REJETE')),
  titre varchar2(200 char) not null,
  fait varchar2(4000 char),
  critere varchar2(2000 char),
  cause varchar2(2000 char),
  risque varchar2(2000 char),
  probabilite number(1) constraint ck_constat_probabilite check (probabilite between 1 and 4),
  impact number(1) constraint ck_constat_impact check (impact between 1 and 4),
  auteur_id number references utilisateur,
  valideur_id number references utilisateur,
  valide_le timestamp,
  motif_rejet varchar2(1000 char),
  nb_preuves number default 0 not null,
  cree_le timestamp default sys_extract_utc(systimestamp) not null,
  constraint uq_constat_numero unique (mission_id, numero),
  constraint uq_constat_mission unique (mission_id, id),
  foreign key (mission_id, mission_controle_id) references mission_controle (mission_id, id),
  -- Vérifiée au COMMIT : le constat et sa première preuve s'insèrent dans la même transaction.
  constraint ck_constat_preuve check (nb_preuves >= 1) deferrable initially deferred,
  constraint ck_constat_auteur check (valideur_id <> auteur_id),
  constraint ck_constat_complet check (
    statut in ('PROPOSE','BROUILLON','REJETE')
    or (fait is not null and critere is not null and cause is not null and risque is not null
        and probabilite is not null and impact is not null and auteur_id is not null)),
  constraint ck_constat_valide check (statut <> 'VALIDE' or (valideur_id is not null and valide_le is not null)),
  constraint ck_constat_rejet check (statut <> 'REJETE' or motif_rejet is not null)
)
/
create table constat_preuve (
  mission_id number not null,
  constat_id number not null,
  preuve_id number not null,
  primary key (constat_id, preuve_id),
  foreign key (mission_id, constat_id) references constat (mission_id, id),
  foreign key (mission_id, preuve_id) references preuve (mission_id, id)
)
/
create table remarque (
  id number generated always as identity primary key,
  constat_id number not null references constat,
  auteur_id number not null references utilisateur,
  texte varchar2(2000 char) not null,
  creee_le timestamp default sys_extract_utc(systimestamp) not null
)
/
create table recommandation (
  id number generated always as identity primary key,
  mission_id number not null,
  constat_id number not null,
  numero number not null,
  texte varchar2(2000 char) not null,
  responsable_id number references utilisateur,
  echeance date,
  etat varchar2(10) default 'OUVERTE' not null
    constraint ck_recommandation_etat check (etat in ('OUVERTE','EN_COURS','REALISEE','CLOSE')),
  motif_renvoi varchar2(1000 char),
  constraint uq_recommandation_numero unique (mission_id, numero),
  constraint uq_recommandation_mission unique (mission_id, id),
  foreign key (mission_id, constat_id) references constat (mission_id, id)
)
/
create table recommandation_preuve (
  mission_id number not null,
  recommandation_id number not null,
  preuve_id number not null,
  primary key (recommandation_id, preuve_id),
  foreign key (mission_id, recommandation_id) references recommandation (mission_id, id),
  foreign key (mission_id, preuve_id) references preuve (mission_id, id)
)
/
create table import_erp (
  id number generated always as identity primary key,
  mission_id number not null,
  preuve_id number not null constraint uq_import_preuve unique,
  nb_lignes number not null,
  importe_par number not null references utilisateur,
  importe_le timestamp default sys_extract_utc(systimestamp) not null,
  foreign key (mission_id, preuve_id) references preuve (mission_id, id)
)
/
create table droit_erp (
  import_id number not null references import_erp,
  ligne number not null,
  identifiant varchar2(60 char) not null,
  nom varchar2(120 char) not null,
  service varchar2(120 char) not null,
  role varchar2(60 char) not null,
  permission varchar2(60 char) not null,
  primary key (import_id, ligne)
)
/
create index ix_droit_erp_permission on droit_erp (import_id, permission, identifiant)
/
create table regle_conflit (
  id number generated always as identity primary key,
  reference varchar2(8) not null constraint uq_regle_reference unique,
  libelle varchar2(200 char) not null,
  permission_a varchar2(60 char) not null,
  permission_b varchar2(60 char) not null,
  risque_type varchar2(2000 char) not null,
  recommandation_type varchar2(2000 char) not null,
  probabilite_defaut number(1) not null check (probabilite_defaut between 1 and 4),
  impact_defaut number(1) not null check (impact_defaut between 1 and 4),
  active number(1) default 1 not null check (active in (0,1)),
  constraint uq_regle_permissions unique (permission_a, permission_b),
  constraint ck_regle_permissions check (permission_a <> permission_b)
)
/
create table conflit (
  id number generated always as identity primary key,
  import_id number not null references import_erp,
  regle_id number not null references regle_conflit,
  constat_id number not null references constat,
  identifiant varchar2(60 char) not null,
  nom varchar2(120 char) not null,
  ligne_a number not null,
  ligne_b number not null,
  constraint uq_conflit unique (import_id, regle_id, identifiant)
)
/
create table outbox (
  id number generated always as identity primary key,
  mission_id number not null references mission,
  demande_par number not null references utilisateur,
  demande_le timestamp default sys_extract_utc(systimestamp) not null,
  statut varchar2(10) default 'EN_ATTENTE' not null
    constraint ck_outbox_statut check (statut in ('EN_ATTENTE','EN_COURS','TERMINE','ECHEC')),
  tentatives number default 0 not null,
  bail_expire_le timestamp,
  pris_par varchar2(80),
  erreur varchar2(500 char)
)
/
create unique index uq_outbox_demande_active
  on outbox (case when statut in ('EN_ATTENTE','EN_COURS') then mission_id end)
/
create table rapport (
  id number generated always as identity primary key,
  outbox_id number not null constraint uq_rapport_demande unique references outbox,
  mission_id number not null references mission,
  contenu blob not null,
  sha256 char(64) not null,
  genere_le timestamp default sys_extract_utc(systimestamp) not null
)
/
-- Sans clé étrangère : une trace doit survivre à ce qu'elle décrit.
create table journal_audit (
  id number generated always as identity primary key,
  horodatage timestamp default sys_extract_utc(systimestamp) not null,
  utilisateur_id number,
  table_cible varchar2(30) not null,
  cle number not null,
  action varchar2(12) not null,
  avant clob,
  apres clob
)
/
