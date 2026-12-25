# Registre des risques du projet

Même cotation que dans l'application : probabilité (1 à 4) × impact (1 à 4). 1 à 3 faible, 4 à 6 moyen, 8 à 9 élevé, 12 à 16 critique.

| N° | Risque (cause et effet) | P | I | Score | Niveau | Réponse | Signal à surveiller |
|---|---|:-:|:-:|:-:|---|---|---|
| RQ-1 | Temps limité (10 h par semaine, examens) : le cycle n'est pas terminé à la soutenance. | 3 | 4 | 12 | critique | Réduire : livrer une tranche complète tôt (phase 3), ne rien ajouter hors périmètre. | Retard de plus d'une semaine sur un jalon. |
| RQ-2 | Code écrit avec une IA et mal compris : impossible de le défendre devant le jury. | 3 | 4 | 12 | critique | Réduire : décisions écrites, 3 questions de jury par phase, relecture de chaque package. | Une question de phase sans réponse. |
| RQ-3 | Règles de détection fausses : conflits manqués ou faux positifs, la fonction phare perd sa crédibilité. | 2 | 4 | 8 | élevé | Réduire : 7 conflits placés exprès, plus des cas pièges qui ne doivent rien déclencher. | Test du jeu de données en échec. |
| RQ-4 | Écart entre le conteneur de développement et le PC Windows (encodage, chemins, droits Oracle) : la démonstration échoue chez toi. | 3 | 3 | 9 | élevé | Réduire : installer sur le PC à la fin de chaque phase dès la phase 2, avec des scripts qui ne visent que `TADQIQ`. | Un script qui marche ici et échoue sur le PC. |
| RQ-5 | Le propriétaire du schéma ou un administrateur peut désactiver un trigger : le journal n'est pas une preuve absolue. | 1 | 3 | 3 | faible | Accepter et le dire : compte applicatif séparé en v1 ; chaînage des empreintes du journal en évolution. | L'application connectée avec `TADQIQ` au lieu de `TADQIQ_APP`. |

Revue du registre : à la fin de chaque phase.
