# Questions de jury et réponses

À lire avec le code ouvert. Pour chaque réponse, sache montrer le fichier.

## Audit SI

**L'outil détecte qu'un utilisateur peut créer un fournisseur et valider son paiement. Pourquoi n'est-ce pas encore un constat ?**
C'est un fait calculé, pas un jugement. L'auditeur doit vérifier le fait, chercher la cause (rôles mal attribués, petite équipe, remplacement), chercher un contrôle compensatoire, apprécier le risque et proposer une recommandation réaliste. C'est pourquoi la proposition a une cause vide et ne passe pas à la relecture sans elle. Voir `db/migrations/V004__pkg_sod.sql`.

**Le cumul prouve-t-il une fraude ?**
Non. Il montre qu'une fraude ou une erreur serait possible sans que personne ne la voie.

**Que vaut une preuve dans Tadqiq ?**
Son empreinte SHA-256 montre que le fichier n'a pas changé depuis son dépôt. Elle ne montre pas que le fichier était vrai au moment du dépôt : c'est à l'auditeur d'en juger la source.

## Base de données Oracle

**Pourquoi un simple `CHECK` ne suffit-il pas pour « au moins une preuve » ?**
Un `CHECK` ne lit que la ligne en cours, et les preuves sont dans une autre table. La colonne `nb_preuves` ramène l'information sur la ligne du constat, un trigger la tient à jour.

**Que change la contrainte différée ?**
Elle est vérifiée au `COMMIT` et non après chaque instruction. On peut donc insérer le constat (0 preuve) puis le lien vers la preuve, dans la même transaction. Si à la fin il n'y a aucune preuve, tout est annulé.

**Qu'est-ce qui empêche l'application d'écrire `nb_preuves = 1` sans preuve ?**
Le compte `TADQIQ_APP` n'a pas le droit d'insérer ni de modifier cette colonne (`V006__droits_application.sql`). Test : `api/tests/test_base.py`.

**Où voit-on les notions de PL/SQL du cours ?**
Packages `pkg_risque`, `pkg_sod`, `pkg_journal`, `pkg_erreurs` ; curseurs explicites et `BULK COLLECT` dans `pkg_sod` ; exceptions nommées dans `pkg_erreurs` ; triggers de ligne et d'instruction dans `V003` ; vues dans `V005`.

**Pourquoi le score de risque n'est-il pas stocké ?**
Il se déduit de deux colonnes. La vue `v_constat` le calcule : il ne peut pas être faux ou périmé.

## Génie logiciel

**Pourquoi trois couches ?**
La route vérifie qui appelle et la forme des données, le service applique les règles métier, le repository contient le SQL. Une règle se change à un seul endroit. Les lectures simples sans règle vont de la route au repository.

**Comment sais-tu que les droits sont vérifiés partout ?**
Un test lit la liste des routes de l'API et échoue si une route n'a pas de règle de droits déclarée, puis vérifie chaque refus (`test_droits.py`).

**Comment éviter les injections SQL ?**
Toutes les valeurs passent par des variables liées. Les seuls fragments de SQL assemblés sont des noms de colonnes écrits dans le code.

## Systèmes distribués

**Que se passe-t-il si le worker est tué en pleine génération ?**
La demande reste « en cours » avec un bail de 2 minutes. Après expiration, un worker la reprend. Le rapport et le statut « terminé » sont écrits dans la même transaction, et `rapport.outbox_id` est unique : jamais deux rapports.

**Le traitement est-il exécuté exactement une fois ?**
Non : il peut être exécuté plusieurs fois, mais son **effet** n'est enregistré qu'une fois.

**Pourquoi pas Kafka ?**
Un seul producteur, un seul type de message, quelques rapports par jour. La table `outbox` suffit et s'écrit dans la même transaction que la demande. Kafka deviendrait utile avec plusieurs consommateurs ou un fort volume.

## Gestion de projet

**La tâche J prend 8 h de plus. La durée du réseau PERT change-t-elle ? Et ton planning seul ?**
Dans le réseau, non : J a 11 h de marge totale, le chemin critique reste à 94 h. Seul, oui : les tâches se font à la suite, la fin recule de 8 h.

**As-tu suivi ton planning ?**
Sois honnête : le code a été produit avec une IA, beaucoup plus vite que prévu. Le PERT reste le plan d'un développeur seul. Ton travail est maintenant de comprendre, essayer et défendre.

## Questions à préparer toi-même

- Quelle partie as-tu conçue, laquelle a été générée, comment l'as-tu vérifiée ?
- Que changerais-tu pour une vraie coopérative ?
- Montre un test qui échoue quand on retire la règle qu'il protège.
