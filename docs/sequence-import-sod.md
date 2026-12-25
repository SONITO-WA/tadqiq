# Diagramme de séquence : import ERP et détection

C'est la fonction phare (UC-05 puis UC-06). Elle traverse les trois couches de l'API et le package PL/SQL.

```mermaid
sequenceDiagram
  actor A as Auditeur
  participant UI as Interface (Next.js)
  participant R as Route (FastAPI)
  participant S as Service
  participant D as Repository
  participant P as pkg_sod (PL/SQL)
  participant DB as Oracle

  A->>UI: Importer le fichier des droits
  UI->>R: POST /missions/{id}/imports-erp
  R->>R: Vérifier session, rôle et membre de la mission
  alt Droit refusé
    R-->>UI: 403
  else Droit accordé
    R->>S: importer(mission, controle, fichier, auditeur)
    S->>S: Vérifier type, taille, colonnes et lignes
    alt Fichier invalide
      S-->>R: Liste des erreurs
      R-->>UI: 422 (ligne, colonne, message)
      UI-->>A: Ligne 42 : la colonne role est vide
    else Fichier valide
      S->>S: Calculer l'empreinte SHA-256
      S->>D: Enregistrer preuve, import et droits
      D->>DB: INSERT paramétrés
      S->>D: Joindre la preuve à l'évaluation du contrôle
      S->>P: detecter(import)
      P->>DB: Lire les règles actives et les droits
      P->>DB: Créer les constats PROPOSE, liés à la preuve
      P->>DB: Créer les conflits (utilisateur, règle, lignes)
      P-->>S: Nombre de conflits et de constats
      S->>DB: COMMIT
      Note over DB: Chaque constat a au moins une preuve, sinon le COMMIT échoue
      S-->>R: Résultat de l'import
      R-->>UI: 201
      UI-->>A: Propositions à traiter
    end
  end

  A->>UI: Accepter la proposition
  UI->>R: POST /constats/{id}/acceptation
  R->>R: Vérifier session, rôle et membre de la mission
  R->>S: accepter(constat, auditeur)
  S->>D: PROPOSE devient BROUILLON, l'auditeur devient auteur
  D->>DB: UPDATE puis COMMIT
  Note over DB: Un trigger écrit le journal d'audit
  R-->>UI: 200
```

Le service ouvre et ferme la transaction. Le package ne fait **pas** de `COMMIT` : ainsi la preuve, les droits et les propositions sont enregistrés ensemble ou pas du tout.
