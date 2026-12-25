# Modèle de données

Deux comptes Oracle dans `XEPDB1` :

- `TADQIQ` possède les tables, les vues, les packages et les triggers. Il sert aux migrations.
- `TADQIQ_APP` ne possède rien. L'API et le worker se connectent avec lui, avec les seuls droits nécessaires.

## Missions, contrôles et constats

```mermaid
erDiagram
  utilisateur ||--o{ mission_membre : "participe"
  mission ||--o{ mission_membre : "a"
  mission ||--|{ mission_controle : "retient"
  controle ||--o{ mission_controle : "est évalué"
  mission ||--o{ preuve : "contient"
  mission_controle ||--o{ mission_controle_preuve : ""
  preuve ||--o{ mission_controle_preuve : ""
  mission_controle ||--o{ constat : "donne lieu à"
  constat ||--|{ constat_preuve : "est justifié par"
  preuve ||--o{ constat_preuve : ""
  constat ||--o{ remarque : "reçoit"
  constat ||--o{ recommandation : "propose"
  recommandation ||--o{ recommandation_preuve : ""
  preuve ||--o{ recommandation_preuve : ""

  utilisateur {
    number id PK
    varchar2 courriel UK
    varchar2 nom
    varchar2 mot_de_passe_hash
    varchar2 role
    number actif
  }
  mission {
    number id PK
    varchar2 reference UK
    varchar2 intitule
    varchar2 perimetre
    date date_debut
    date date_fin
    number chef_id FK
    number donnees_fictives
    number dernier_numero_preuve
    number dernier_numero_constat
    number dernier_numero_recommandation
  }
  mission_membre {
    number mission_id PK
    number utilisateur_id PK
  }
  controle {
    number id PK
    varchar2 reference UK
    varchar2 domaine
    varchar2 intitule
    varchar2 critere_attendu
  }
  mission_controle {
    number id PK
    number mission_id FK
    number controle_id FK
    varchar2 resultat
    varchar2 commentaire
    number evalue_par FK
  }
  preuve {
    number id PK
    number mission_id FK
    number numero
    varchar2 nom_fichier
    varchar2 type_mime
    number taille
    char sha256
    blob contenu
    number deposee_par FK
    timestamp deposee_le
  }
  mission_controle_preuve {
    number mission_id FK
    number mission_controle_id PK
    number preuve_id PK
  }
  constat {
    number id PK
    number mission_id FK
    number mission_controle_id FK
    number numero
    varchar2 statut
    varchar2 titre
    varchar2 fait
    varchar2 critere
    varchar2 cause
    varchar2 risque
    number probabilite
    number impact
    number auteur_id FK
    number valideur_id FK
    varchar2 motif_rejet
    number nb_preuves
  }
  constat_preuve {
    number mission_id FK
    number constat_id PK
    number preuve_id PK
  }
  remarque {
    number id PK
    number constat_id FK
    number auteur_id FK
    varchar2 texte
    timestamp creee_le
  }
  recommandation {
    number id PK
    number mission_id FK
    number constat_id FK
    number numero
    varchar2 texte
    number responsable_id FK
    date echeance
    varchar2 etat
    varchar2 motif_renvoi
  }
  recommandation_preuve {
    number mission_id FK
    number recommandation_id PK
    number preuve_id PK
  }
```

## ERP, rapport, session et journal

```mermaid
erDiagram
  preuve ||--o| import_erp : "est le fichier de"
  import_erp ||--|{ droit_erp : "contient"
  import_erp ||--o{ conflit : "révèle"
  regle_conflit ||--o{ conflit : "est violée"
  constat ||--o{ conflit : "regroupe"
  mission ||--o{ outbox : "demande"
  outbox ||--o| rapport : "produit"
  utilisateur ||--o{ session_utilisateur : "ouvre"

  import_erp {
    number id PK
    number mission_id FK
    number preuve_id FK
    number nb_lignes
    timestamp importe_le
  }
  droit_erp {
    number import_id PK
    number ligne PK
    varchar2 identifiant
    varchar2 nom
    varchar2 service
    varchar2 role
    varchar2 permission
  }
  regle_conflit {
    number id PK
    varchar2 reference UK
    varchar2 libelle
    varchar2 permission_a
    varchar2 permission_b
    varchar2 risque_type
    varchar2 recommandation_type
    number probabilite_defaut
    number impact_defaut
    number active
  }
  conflit {
    number id PK
    number import_id FK
    number regle_id FK
    number constat_id FK
    varchar2 identifiant
    varchar2 nom
    number ligne_a
    number ligne_b
  }
  outbox {
    number id PK
    number mission_id FK
    varchar2 statut
    number tentatives
    timestamp bail_expire_le
    varchar2 pris_par
    varchar2 erreur
  }
  rapport {
    number id PK
    number outbox_id UK
    number mission_id FK
    blob contenu
    char sha256
    timestamp genere_le
  }
  session_utilisateur {
    char jeton_hash PK
    number utilisateur_id FK
    timestamp expire_le
  }
  journal_audit {
    number id PK
    timestamp horodatage
    number utilisateur_id
    varchar2 table_cible
    number cle
    varchar2 action
    clob avant
    clob apres
  }
```

`journal_audit` n'a volontairement aucune clé étrangère : une trace doit survivre à ce qu'elle décrit.

## Règles garanties par la base

Elles restent vraies même si l'API a un défaut.

| Règle | Moyen |
|---|---|
| Un constat a au moins une preuve | `nb_preuves` tenu par un trigger sur `constat_preuve`, et `CHECK (nb_preuves >= 1) DEFERRABLE INITIALLY DEFERRED` |
| La preuve et le constat sont de la même mission | Clés étrangères composées avec `mission_id` |
| L'auteur ne valide pas son constat | `CHECK (valideur_id <> auteur_id)` |
| Un constat validé a un auteur et un valideur | `CHECK` sur le statut |
| La cause est remplie avant la relecture | `CHECK` sur le statut |
| Probabilité et impact entre 1 et 4 | `CHECK` |
| Pas de conflit en double | `UNIQUE (import_id, regle_id, identifiant)` |
| Une seule demande de rapport active par mission | Index unique sur `CASE WHEN statut IN ('EN_ATTENTE','EN_COURS') THEN mission_id END` |
| Une demande produit au plus un rapport | `UNIQUE (outbox_id)` |
| Un constat validé ou rejeté ne change plus | Trigger `tr_constat_fige` |
| Le journal est en ajout seul | Trigger qui refuse `UPDATE` et `DELETE`, et aucun droit d'écriture pour `TADQIQ_APP` |

Chacune de ces règles importantes a un test dans `api/tests/test_base.py` ou `test_worker.py`.

## PL/SQL

| Objet | Rôle |
|---|---|
| `pkg_risque` | `score(probabilite, impact)` et `niveau(score)` |
| `pkg_sod` | `detecter(import_id)` : curseur sur les règles actives, propositions, conflits |
| `v_constat` | Constat avec référence, score et niveau calculés par `pkg_risque` |
| `v_a_traiter` | Ce que chaque utilisateur doit traiter |
| `reference_de` | Forme les références `K-03`, `P-12`, `R-02` |
| `pkg_journal` | Écrit une ligne du journal |
| Triggers de journal | Sur `mission_controle`, `preuve`, `constat`, `recommandation` |
| `pkg_erreurs` | Exceptions nommées, par exemple `e_import_introuvable` |

Le score n'est pas stocké : la vue le calcule, il ne peut donc pas être périmé.
