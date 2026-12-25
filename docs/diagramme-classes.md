# Diagramme de classes

Vue métier : les classes et leurs opérations. Les colonnes et les clés sont dans `modele-donnees.md`.

```mermaid
classDiagram
  direction LR

  class Utilisateur {
    nom
    courriel
    role
  }
  class Mission {
    reference
    intitule
    perimetre
    dateDebut
    dateFin
    statut
  }
  class Controle {
    reference
    intitule
    critereAttendu
  }
  class Evaluation {
    resultat
    commentaire
    evaluer()
  }
  class Preuve {
    reference
    nomFichier
    empreinteSha256
    verifierEmpreinte()
  }
  class Constat {
    reference
    statut
    titre
    fait
    critere
    cause
    risque
    accepter()
    rejeter(motif)
    soumettre()
    valider()
    renvoyer(remarque)
  }
  class Cotation {
    probabilite
    impact
    score()
    niveau()
  }
  class Remarque {
    texte
    date
  }
  class Recommandation {
    reference
    texte
    echeance
    etat
    demarrer()
    declarerRealisee()
    clore()
  }
  class ImportERP {
    date
    nombreLignes
    detecterConflits()
  }
  class DroitERP {
    ligne
    identifiant
    role
    permission
  }
  class RegleConflit {
    reference
    permissionA
    permissionB
  }
  class Conflit {
    identifiant
    ligneA
    ligneB
  }
  class Rapport {
    dateGeneration
    empreinteSha256
  }

  Mission "*" --> "1..*" Utilisateur : équipe
  Mission "1" *-- "1..*" Evaluation
  Evaluation "*" --> "1" Controle
  Mission "1" *-- "*" Preuve
  Evaluation "*" --> "*" Preuve : s'appuie sur
  Evaluation "1" --> "*" Constat : donne lieu à
  Constat "*" --> "1..*" Preuve : justifié par
  Constat "1" *-- "1" Cotation
  Constat "1" *-- "*" Remarque
  Constat "1" *-- "*" Recommandation
  Constat "*" --> "0..1" Utilisateur : auteur
  Constat "*" --> "0..1" Utilisateur : valideur
  Recommandation "*" --> "0..1" Utilisateur : responsable
  Recommandation "*" --> "*" Preuve : réalisation
  ImportERP "1" --> "1" Preuve : fichier source
  ImportERP "1" *-- "1..*" DroitERP
  ImportERP "1" *-- "*" Conflit
  Conflit "*" --> "1" RegleConflit
  Conflit "*" --> "1" Constat : regroupé dans
  Mission "1" *-- "*" Rapport
```

## Trois points à savoir défendre

- **`Evaluation` est une classe à part.** Un contrôle du catalogue sert à plusieurs missions ; son résultat appartient à une mission.
- **`Constat` vers `Preuve` est en `1..*`.** C'est la règle du produit, écrite dans le modèle.
- **`Conflit` n'est pas un `Constat`.** Le conflit est un fait calculé (un utilisateur, une règle, deux lignes du CSV). Le constat est un jugement de l'auditeur, qui regroupe les conflits d'une même règle.

L'auteur est à `0..1` car une proposition de la détection n'a pas encore d'auteur. L'auditeur qui l'accepte le devient.
