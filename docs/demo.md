# Démonstration en 5 minutes

**Avant :** les trois programmes tournent, `python -m tadqiq.demo` a été lancé. Ouvrir trois navigateurs ou profils différents (chef, auditeur, audité) pour ne pas se reconnecter sans cesse. Avoir sous la main `donnees\droits-erp-demo.csv` et un petit PDF.

| Temps | Compte | Geste | Phrase à dire |
|---|---|---|---|
| 0:00 | chef | Page « À traiter » : ouvrir le constat sur les sauvegardes. | « L'accueil répond à une question : que dois-je traiter aujourd'hui ? » |
| 0:30 | chef | Survoler `K-01` dans la chaîne, puis cliquer `P-01`. | « La marge est le cœur : une référence montre tout ce qui lui est lié. » |
| 1:00 | chef | « Revérifier l'empreinte » sur la preuve, puis « Valider le constat ». | « L'empreinte prouve que le fichier n'a pas changé. L'auteur ne peut pas valider son propre constat. » |
| 1:30 | auditeur | Mission > Droits ERP : importer le CSV. | « 151 lignes, 60 utilisateurs : 7 conflits, 6 constats proposés. Rien n'est validé. » |
| 2:00 | auditeur | Ouvrir la proposition « fournisseur et paiement », montrer les lignes. « Accepter ». | « Deux personnes peuvent créer un fournisseur et le payer. Chaque ligne du fichier est citée. » |
| 2:30 | auditeur | Contrôles : évaluer `C-07` « non conforme ». | « Le constat s'appuie sur un contrôle évalué. » |
| 3:00 | auditeur | « Modifier le constat » : cause, responsable Hassan, échéance. « Soumettre ». | « La cause, l'outil ne peut pas la deviner : c'est le travail de l'auditeur. » |
| 3:30 | chef | « Renvoyer avec une remarque », auditeur resoumet, chef valide. | « Les remarques de relecture sont en bleu, et seulement elles. » |
| 4:00 | audité | « Démarrer », puis « Déclarer réalisée » avec le PDF. | « L'audité ne voit que ses recommandations, et ne les clôt pas. » |
| 4:30 | chef | Mission > Rapport : « Demander le rapport PDF », télécharger, cliquer une référence dans le PDF. | « Le worker produit le PDF. De la recommandation à la preuve en un clic. » |

**Si l'on demande une preuve de robustesse :** arrêter le worker avec `Ctrl+C`, demander un rapport (il reste « En attente »), relancer le worker.
