# Jeu de données de démonstration

**Données fictives.** Coopérative agricole Tifawin, Souss-Massa. Les personnes n'existent pas.

Fichier : `donnees/droits-erp-demo.csv`, 151 lignes, 60 utilisateurs, 12 rôles, 8 règles.

## Les 7 conflits placés exprès

| Règle | Utilisateur | Droit A (ligne, rôle) | Droit B (ligne, rôle) |
|---|---|---|---|
| S-01 | `y.jabri` | FOURNISSEUR_CREER (13, REFERENTIEL_FOURNISSEURS) | PAIEMENT_VALIDER (15, TRESORERIE) |
| S-01 | `n.wakrim` | FOURNISSEUR_CREER (29, REFERENTIEL_FOURNISSEURS) | PAIEMENT_VALIDER (31, TRESORERIE) |
| S-02 | `i.oubella` | COMMANDE_CREER (48, ACHATS_SAISIE) | COMMANDE_APPROUVER (50, ACHATS_APPROBATION) |
| S-03 | `z.lahcen` | COMMANDE_CREER (69, ACHATS_SAISIE) | RECEPTION_SAISIR (71, MAGASINIER) |
| S-05 | `l.naciri` | CLIENT_CREER (85, COMMERCIAL) | AVOIR_ACCORDER (87, RESPONSABLE_COMMERCIAL) |
| S-07 | `o.elfassi` | STOCK_AJUSTER (116, MAGASINIER) | INVENTAIRE_VALIDER (118, CHEF_MAGASIN) |
| S-08 | `h.idbella` | EMPLOYE_CREER (139, RESSOURCES_HUMAINES) | PAIE_VALIDER (141, DIRECTION_PAIE) |

Ils donnent **6 constats proposés** : `S-01` concerne deux utilisateurs.
Les règles `S-04` et `S-06` ne sont violées par personne : elles vérifient que l'outil se tait.

## Les cas pièges : aucune alerte attendue

| Utilisateur | Rôles cumulés |
|---|---|
| `m.rahmani` | REFERENTIEL_FOURNISSEURS + ACHATS_SAISIE |
| `h.tazi` | TRESORERIE + CAISSE |
| `h.gouzal` | COMMERCIAL + CAISSE |
| `m.sabir` | ACHATS_APPROBATION + MAGASINIER |
| `r.mansouri` | RESSOURCES_HUMAINES + COMPTABLE_FOURNISSEURS |
| `m.idbella` | CHEF_MAGASIN + ACHATS_SAISIE |
| `m.gouzal` | DIRECTION_PAIE + TRESORERIE |
| `m.jabri` | RESPONSABLE_COMMERCIAL + ACHATS_APPROBATION |

## Les 12 rôles

| Rôle | Service | Droits |
|---|---|---|
| ACHATS_SAISIE | Achats | COMMANDE_CREER, FOURNISSEUR_CONSULTER |
| ACHATS_APPROBATION | Achats | COMMANDE_APPROUVER, FOURNISSEUR_CONSULTER |
| REFERENTIEL_FOURNISSEURS | Achats | FOURNISSEUR_CREER, FOURNISSEUR_CONSULTER |
| MAGASINIER | Magasin | RECEPTION_SAISIR, STOCK_AJUSTER, STOCK_CONSULTER |
| CHEF_MAGASIN | Magasin | INVENTAIRE_VALIDER, STOCK_CONSULTER |
| COMPTABLE_FOURNISSEURS | Comptabilité | FACTURE_SAISIR, ECRITURE_SAISIR |
| TRESORERIE | Comptabilité | PAIEMENT_VALIDER, BANQUE_CONSULTER |
| CAISSE | Ventes | ENCAISSEMENT_SAISIR |
| COMMERCIAL | Ventes | CLIENT_CREER, FACTURE_CLIENT_EMETTRE |
| RESPONSABLE_COMMERCIAL | Ventes | AVOIR_ACCORDER, VENTES_CONSULTER |
| RESSOURCES_HUMAINES | Ressources humaines | EMPLOYE_CREER, CONGE_SAISIR |
| DIRECTION_PAIE | Direction | PAIE_VALIDER, ECRITURE_CONSULTER |
