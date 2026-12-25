# Exigences de Tadqiq, version 1

`EF` = exigence fonctionnelle, `ENF` = exigence non fonctionnelle. Chaque ligne se vérifie par un test ou une mesure.

## Références utilisées partout

| Préfixe | Objet | Portée du numéro |
|---|---|---|
| `M-01` | Mission | application |
| `C-07` | Contrôle | catalogue des contrôles |
| `P-12` | Preuve | mission |
| `K-03` | Constat | mission |
| `R-02` | Recommandation | mission |
| `S-04` | Règle de séparation des tâches | catalogue des règles |

## Exigences fonctionnelles

| N° | Exigence | Critère de vérification |
|---|---|---|
| EF-01 | Un utilisateur se connecte avec son courriel et son mot de passe. | Mot de passe faux : refus avec le même message que courriel inconnu. La session expire après 8 h. |
| EF-02 | Chaque route de l'API vérifie la session, le rôle et l'appartenance à la mission. | Pour chaque route, un test par rôle. Sans session : 401. Sans droit : 403. |
| EF-03 | Le chef de mission crée une mission : intitulé, périmètre, date de début, date de fin, équipe, contrôles choisis. | Refus si la date de fin précède la date de début, si l'équipe n'a aucun auditeur ou s'il n'y a aucun contrôle. |
| EF-04 | L'auditeur évalue un contrôle : conforme, partiel, non conforme ou non applicable. | Commentaire obligatoire pour partiel, non conforme et non applicable. |
| EF-05 | L'auditeur dépose une preuve PDF, PNG, JPEG ou CSV de 10 Mo au plus. | Le type est vérifié sur le contenu, pas sur l'extension. Un fichier refusé n'est pas enregistré. |
| EF-06 | L'empreinte SHA-256 est calculée au dépôt et revérifiable. | « Revérifier l'empreinte » affiche identique ou différente, avec la date de la vérification. |
| EF-07 | L'auditeur importe un CSV des droits ERP : `identifiant;nom;service;role;permission`. | UTF-8, séparateur `;` ou `,`. Une erreur annule tout l'import. Chaque erreur donne la ligne et la colonne. |
| EF-08 | Le CSV importé devient une preuve de la mission. | Après l'import, une preuve `P-nn` avec son empreinte existe. |
| EF-09 | L'application détecte les cumuls interdits d'après les règles stockées en table. | Sur le jeu de démonstration : 7 conflits attendus trouvés, 0 faux positif. |
| EF-10 | La détection propose un constat par règle violée, avec la liste des utilisateurs et les lignes du CSV. | Chaque constat proposé est relié à la preuve CSV. Relancer la détection ne crée aucun doublon. |
| EF-11 | L'auditeur accepte, corrige ou rejette une proposition. | Le rejet exige un motif. Aucune proposition n'entre au rapport sans acceptation puis validation. |
| EF-12 | L'auditeur rédige un constat : titre, fait, critère, cause, risque, probabilité, impact, recommandation. | Tous ces champs sont obligatoires à la soumission. Le contrôle lié doit être partiel ou non conforme. |
| EF-13 | Aucun constat n'existe sans au moins une preuve de la même mission. | La base refuse la transaction, même si l'API est contournée. |
| EF-14 | La base calcule le score (probabilité × impact, de 1 à 4 chacun) et le niveau. | 1 à 3 faible, 4 à 6 moyen, 8 à 9 élevé, 12 à 16 critique. Les 16 combinaisons sont testées. |
| EF-15 | Le chef de mission valide un constat ou le renvoie avec une remarque. | Renvoi sans remarque : refus. |
| EF-16 | L'auteur d'un constat ne peut pas le valider. | La base refuse, et l'API répond 403. |
| EF-17 | Un constat en relecture ou validé ne se modifie plus. | Toute tentative de modification est refusée. |
| EF-18 | Chaque recommandation a un responsable (rôle audité) et une échéance. | Sans eux, le constat ne peut pas être validé. |
| EF-19 | Une recommandation suit : ouverte, en cours, réalisée, close. | L'audité passe à « en cours » et à « réalisée » (avec au moins une preuve). L'auditeur clôt ou renvoie en cours avec un motif. |
| EF-20 | L'audité voit seulement ses recommandations de constats validés. | Demander celle d'un autre renvoie 404. |
| EF-21 | L'accueil liste ce que l'utilisateur doit traiter. | Auditeur : propositions, constats renvoyés, recommandations à vérifier. Chef : constats à relire. Audité : ses recommandations, échéances les plus proches d'abord. |
| EF-22 | Le chef de mission demande le rapport PDF. | Seuls les constats validés y figurent, avec leurs preuves et empreintes. Les constats non validés sont signalés avant la demande. |
| EF-23 | Chaque élément d'un constat se remonte en un clic : recommandation, constat, contrôle, preuve. | Parcours vérifié par le test de bout en bout. |
| EF-24 | Les évaluations, preuves, constats et recommandations alimentent un journal en ajout seul. | Une ligne par création, modification ou suppression. Le compte de l'application ne peut ni modifier ni effacer le journal. |

## Exigences non fonctionnelles

| N° | Exigence | Critère de vérification |
|---|---|---|
| ENF-01 | Mots de passe hachés avec Argon2id. | Aucun mot de passe en clair en base ou dans les journaux. |
| ENF-02 | Toutes les requêtes sont paramétrées. | Relecture du code, et test avec des apostrophes dans les champs. |
| ENF-03 | Aucun secret dans Git. | `.env` ignoré, `.env.example` sans valeur réelle. |
| ENF-04 | Import de 1 000 lignes et détection en moins de 5 s. | Mesure sur le PC de démonstration. |
| ENF-05 | Une liste de 500 lignes s'affiche en moins de 2 s. | Mesure dans le navigateur. |
| ENF-06 | Un rapport de 30 constats est produit en moins de 30 s. | Mesure sur le worker. |
| ENF-07 | Un arrêt brutal du worker ne perd ni ne double un rapport. | Test : tuer le worker en cours de travail, puis le relancer. Un seul rapport existe. |
| ENF-08 | Contraste AA : 4,5:1 pour le texte, 3:1 pour les éléments d'interface. | Calcul sur chaque couple de couleurs. |
| ENF-09 | Tout se fait au clavier, avec un focus visible. | Parcours complet sans souris. |
| ENF-10 | Lisible à 1440, 1024 et 390 px. | Captures aux trois largeurs, sans défilement horizontal de la page. |
| ENF-11 | Installation sur Windows avec Oracle 21c XE en suivant le README. | Installation faite sur un schéma vide. |

## Droits par rôle

| Action | Auditeur | Chef de mission | Audité |
|---|:-:|:-:|:-:|
| Créer une mission | non | oui | non |
| Consulter une mission dont il est membre | oui | oui | non |
| Évaluer un contrôle, déposer une preuve de mission | oui | non | non |
| Importer les droits ERP, traiter les propositions | oui | non | non |
| Rédiger et soumettre un constat | oui | non | non |
| Valider ou renvoyer un constat | non | oui | non |
| Faire avancer sa recommandation, y joindre une preuve | non | non | oui |
| Clore ou renvoyer une recommandation | oui | non | non |
| Demander le rapport | non | oui | non |
| Télécharger le rapport | oui | oui | non |

## Hors périmètre

Paiement, multi-entreprise, application mobile, chatbot, IA générative. La gestion des comptes à l'écran n'est pas demandée : les comptes de démonstration sont créés par script.
