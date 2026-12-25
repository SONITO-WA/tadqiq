# Cas d'utilisation

Mermaid n'a pas de diagramme de cas d'utilisation UML. Le schéma ci-dessous en reprend le contenu avec un graphe : les rectangles à gauche sont les acteurs, les formes arrondies sont les cas, le cadre est le système. `[À VÉRIFIER]` : si ton professeur exige la notation UML exacte (bonshommes, `include`, `extend`), il faudra le redessiner avec un autre outil.

```mermaid
flowchart LR
  chef["Chef de mission"]
  aud["Auditeur"]
  ae["Audité"]
  wk["Worker (système)"]

  subgraph Tadqiq
    uc0(["UC-00 Se connecter"])
    uc1(["UC-01 Créer une mission"])
    uc2(["UC-02 Évaluer un contrôle"])
    uc3(["UC-03 Déposer une preuve"])
    uc4(["UC-04 Vérifier une empreinte"])
    uc5(["UC-05 Importer les droits ERP"])
    uc6(["UC-06 Traiter une proposition"])
    uc7(["UC-07 Rédiger un constat"])
    uc8(["UC-08 Relire un constat"])
    uc9(["UC-09 Avancer une recommandation"])
    uc10(["UC-10 Vérifier et clore"])
    uc11(["UC-11 Demander le rapport"])
    uc12(["UC-12 Produire le PDF"])
  end

  chef --- uc1 & uc8 & uc11
  aud --- uc2 & uc3 & uc4 & uc5 & uc6 & uc7 & uc10
  ae --- uc9
  wk --- uc12
  uc5 -. inclut .-> uc3
  uc11 -. déclenche .-> uc12
```

`UC-00` est un préalable à tous les cas des trois acteurs humains.

## Cas détaillés

### UC-05 Importer les droits ERP

- **Acteur :** auditeur membre de la mission.
- **Préconditions :** mission en cours ; un contrôle de séparation des tâches fait partie de la mission.
- **Scénario principal :**
  1. L'auditeur choisit le fichier CSV et le contrôle concerné.
  2. Le système vérifie le type, la taille et les colonnes.
  3. Il enregistre le fichier comme preuve et calcule son empreinte.
  4. Il charge les droits, puis lance la détection.
  5. Il affiche les constats proposés, avec les utilisateurs et les lignes en cause.
- **Alternatives :**
  - 2a. Fichier invalide : rien n'est enregistré, la liste des erreurs indique ligne et colonne.
  - 4a. Aucun conflit : la preuve est gardée, aucun constat n'est proposé, l'écran le dit.
- **Postcondition :** preuve, droits et propositions enregistrés dans une seule transaction.

### UC-07 Rédiger un constat

- **Acteur :** auditeur membre de la mission.
- **Préconditions :** au moins une preuve existe dans la mission.
- **Scénario principal :**
  1. L'auditeur part d'un contrôle évalué partiel ou non conforme.
  2. Il choisit au moins une preuve et saisit un titre : le brouillon est créé.
  3. Il complète fait, critère, cause, risque, probabilité, impact et recommandation.
  4. Il soumet le constat à la relecture.
- **Alternatives :**
  - 2a. Aucune preuve choisie : le constat n'est pas créé.
  - 4a. Champ manquant : la soumission est refusée et nomme le champ.

### UC-08 Relire un constat

- **Acteur :** chef de mission de la mission.
- **Préconditions :** constat en relecture ; le relecteur n'en est pas l'auteur.
- **Scénario principal :** il ouvre le constat, remonte aux preuves, puis valide.
- **Alternative :** il renvoie le constat avec une remarque ; l'auditeur corrige et soumet de nouveau.

## Cycle de vie d'un constat

```mermaid
stateDiagram-v2
  [*] --> PROPOSE : détection ERP
  [*] --> BROUILLON : rédaction
  PROPOSE --> BROUILLON : accepter
  PROPOSE --> REJETE : rejeter avec motif
  BROUILLON --> EN_RELECTURE : soumettre
  EN_RELECTURE --> VALIDE : valider
  EN_RELECTURE --> RENVOYE : renvoyer avec remarque
  RENVOYE --> EN_RELECTURE : corriger et soumettre
  VALIDE --> [*]
  REJETE --> [*]
```

## Cycle de vie d'une recommandation

```mermaid
stateDiagram-v2
  [*] --> OUVERTE : constat validé
  OUVERTE --> EN_COURS : audité
  EN_COURS --> REALISEE : audité, avec preuve
  REALISEE --> CLOSE : auditeur
  REALISEE --> EN_COURS : auditeur, avec motif
  CLOSE --> [*]
```
