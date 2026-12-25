# Journal des décisions

## Phase 0 : cadrage

| N° | Choix | Raison | Alternative rejetée |
|---|---|---|---|
| D-01 | Un constat par règle violée, avec la liste des utilisateurs. Les 7 conflits sont des couples (utilisateur, règle). | La cause et la recommandation sont communes. | Un constat par utilisateur : rapport répétitif. |
| D-02 | L'audité déclare « réalisée » avec une preuve, l'auditeur clôt. | Personne ne valide son propre travail. | L'audité clôt lui-même. |
| D-03 | Le chef de mission relit et ne rédige pas. La base interdit en plus à un auteur de valider. | Une mission n'a qu'un chef : s'il rédigeait, personne ne pourrait valider. | Le chef rédige et un second chef valide. |
| D-04 | Rôle porté par le compte, accès limité aux missions dont on est membre. | Simple à expliquer et à tester. | Un rôle différent par mission. |
| D-05 | Deux comptes Oracle : `TADQIQ` (objets) et `TADQIQ_APP` (connexion). | L'application ne peut pas désactiver un trigger ni effacer le journal. | Un seul compte, propriétaire de tout. |
| D-06 | Les fichiers des preuves sont des `BLOB` dans Oracle, 10 Mo au plus. | Fichier, empreinte et métadonnées sont enregistrés ensemble, avec une seule sauvegarde. | Dossier sur disque : base plus légère, mais fichiers orphelins ou modifiables à côté. La limite de 12 Go de XE suffit ici `[À VÉRIFIER]`. |
| D-07 | « Au moins une preuve » garanti par une contrainte différée. | La règle du produit ne doit pas dépendre du code de l'API. | Contrôle dans le service Python seulement. |
| D-08 | La base garantit les invariants, le service gère l'enchaînement des états. | Chaque règle a un seul endroit, facile à montrer. | Tout le flux dans des procédures PL/SQL. |
| D-09 | Une proposition de la détection est un constat au statut `PROPOSE`. | Mêmes champs et même cycle qu'un constat. | Une table `proposition` séparée, puis une recopie. |
| D-10 | Une seule ligne de CSV par couple utilisateur, rôle, permission. | Un seul fichier à exporter, et chaque conflit renvoie à ses lignes. | Deux fichiers (utilisateurs-rôles et rôles-permissions). |
| D-11 | Cotation 1 à 4 × 1 à 4, quatre niveaux. | Pas de case « milieu » où se réfugier. | Échelle 1 à 5. `[À VÉRIFIER]` avec la matrice du cours. |
| D-12 | Développement sur Oracle 21c XE en conteneur, installation vérifiée sur le PC Windows. | Les tests peuvent être lancés à chaque changement. | Tester seulement sur le PC. |

## Ce qui attend tes cours

Aucun PDF n'a été fourni. Sont à confirmer : la notation des cas d'utilisation, la forme du PERT, l'échelle de cotation et le vocabulaire d'audit (fait, critère, cause, risque, recommandation).

## Phases 1 à 6 : réalisation

| N° | Choix | Raison | Alternative rejetée |
|---|---|---|---|
| D-13 | Les phases 1 à 6 sont livrées d'un bloc, à la demande de l'élève. La maquette statique est remplacée par des captures de l'écran réel. | Demande explicite du résultat final. | Arrêt et validation à chaque phase. |
| D-14 | Seul l'auteur modifie et soumet son constat. | Un constat a un responsable clair. | Toute l'équipe peut modifier. |
| D-15 | Constat validé ou rejeté figé par un trigger. | Le rapport ne doit pas changer après la relecture. | Contrôle dans l'API seulement. |
| D-16 | Session côté serveur, cookie `HttpOnly` et `SameSite=Lax`, seule l'empreinte du jeton en base. | Révocable et simple à expliquer. | Jeton JWT dans le navigateur. |
| D-17 | L'interface relaie `/api` vers l'API : une seule origine. | Pas de CORS, cookie protégé. | Deux origines et CORS. |
| D-18 | Champs, listes et boutons natifs du navigateur, sans bibliothèque de composants. | Accessibles au clavier sans code de plus. | Bibliothèque de dialogues sans style. |
| D-19 | PDF avec ReportLab et polices standard. | S'installe avec `pip` sous Windows. | Conversion HTML vers PDF, qui demande des bibliothèques système. |
| D-20 | Le fichier ERP importé justifie aussi l'évaluation du contrôle. | La chaîne contrôle vers preuve est visible sans geste de plus. | Le rattacher à la main. |
| D-21 | L'identité du journal est effacée côté serveur (`dbms_session.clear_identifier`). | Affecter une chaîne vide dans le pilote coupait la connexion avec Oracle 21c XE (`ORA-03137`). | Laisser l'identité sur la connexion réutilisée. |
| D-22 | Les chiffres tabulaires sont limités aux colonnes de chiffres. | La police élargit aussi la ponctuation. | Sur toute la page. |
