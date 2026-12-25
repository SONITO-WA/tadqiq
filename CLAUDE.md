# Tadqiq (تدقيق)

Application web d'audit de SI, de la preuve jusqu'au rapport. Projet d'élève ingénieur : chaque choix doit pouvoir être défendu devant un jury. Répondre en français simple.

**Règle du produit : aucun constat sans preuve.** Rapport : recommandation → constat → contrôle → preuve, en un clic. Rien n'est validé automatiquement.

Lire `docs/decisions.md` avant de changer un choix. Si `docs/cours/` contient des PDF, les lire d'abord : le vocabulaire et les méthodes des professeurs gagnent. Signaler les différences.

Hors périmètre v1 : paiement, multi-entreprise, mobile, chatbot, IA générative.

## Technique

- Oracle 21c XE, schéma dédié. **Ne jamais toucher à `PDB_G2`, `RH_G2`, `COMPTA_G2`, `SCOLARITE_G2`.**
- API : Python, FastAPI, `python-oracledb`. Couches : route → service → repository.
- Interface : Next.js, TypeScript strict, CSS à variables. Pas de bibliothèque de composants visuels ; une bibliothèque sans style est permise pour menus et dialogues.
- Asynchrone : table `outbox` + worker séparé. Il supporte un arrêt brutal et ne produit pas deux fois le même rapport. Kafka : évolution documentée seulement.
- **En PL/SQL et nulle part ailleurs :** package de cotation des risques, package de détection des conflits (règles en table), triggers du journal d'audit en ajout seul, exceptions métier nommées, migrations numérotées.
- Sécurité : requêtes paramétrées, Argon2, secrets dans `.env` (jamais commité), type et taille des fichiers contrôlés, droits vérifiés à chaque route.

## Interface : le papier de travail de l'auditeur

- Signature : la **marge**, colonne de références à gauche (`C-07`, `P-12`, `K-03`). Survol ou sélection met en évidence tout ce qui est lié. Le reste est calme.
- Couleurs (contraste AA à vérifier) : feuille `#F3F7F4`, surface `#FFFFFF`, lignes `#CBD8D0`, encre `#15211B`, secondaire `#4C5C53`, vert registre `#1D5B43` (actions, sélection), rouge crayon `#B9301C` (**uniquement** constats et risques élevés), bleu relecture `#2A4B96` (**uniquement** remarques du chef de mission).
- Schibsted Grotesk (interface), Martian Mono (références et empreintes seulement), polices hébergées dans le projet, chiffres tabulaires.
- Tableaux denses, alignés à gauche, filets fins. Une action principale par écran. L'accueil répond à « qu'est-ce que je dois traiter aujourd'hui ? ».
- Mouvement : 120 à 200 ms, pour un lien ou un changement d'état. Respecter `prefers-reduced-motion`.
- **Refusé :** dégradés violets ou bleus, verre, halos, flou ; grilles de cartes identiques ; rangée de gros chiffres ; coins très arrondis avec ombre ; badges partout ; emojis ; étiquettes en majuscules au-dessus des titres ; animations au défilement ; textes creux ; boutons sans effet ; fausses statistiques ou témoignages.
- **Exigé :** états vide, chargement, erreur, succès, accès refusé, texte très long, 0 et 500 lignes ; erreurs précises (« Ligne 42 : la colonne `role` est vide ») ; boutons qui disent l'action ; clavier complet et focus visible ; lisible à 1440, 1024 et 390 px.

## Code

- Mêmes noms métier en base, dans l'API et à l'écran (`mission`, `preuve`, `constat`).
- Fonctions courtes. Pas d'abstraction sans deux usages réels.
- Commentaires : le **pourquoi** seulement.
- Ni code mort, `TODO` oublié, `any`, `console.log` ou dépendance inutile.
- Un commit par changement logique, message précis.
- Tests : règles PL/SQL, droits par rôle, import CSV invalide, parcours complet preuve → rapport.

## Déroulement

La version 1 est livrée (D-13). Pour toute évolution : lancer les tests et montrer le vrai résultat ; résumé en 5 lignes max ; décisions dans `docs/decisions.md` (choix, raison, alternative rejetée) ; tenir `docs/soutenance.md` à jour.

Tests : `cd api && python -m pytest` ; `cd web && npm run types && npm run e2e`.

Données de démonstration fictives (coopérative du Souss-Massa). Ne jamais inventer de loi, norme ou article ; une référence incertaine devient `[À VÉRIFIER]`.
