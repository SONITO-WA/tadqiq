-- Contrôles et règles rédigés pour le projet ; ils ne reprennent le texte d'aucune norme.
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-01', 'Habilitations',
  q'[Chaque compte correspond à une personne identifiée]',
  q'[Aucun compte partagé ou anonyme n'accède aux applications de gestion.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-02', 'Habilitations',
  q'[Les comptes des personnes parties sont désactivés]',
  q'[Un compte est désactivé au plus tard le jour du départ de la personne.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-03', 'Habilitations',
  q'[Les droits sont revus périodiquement]',
  q'[Chaque responsable confirme par écrit, au moins une fois par an, les droits de son équipe.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-04', 'Sauvegardes',
  q'[Les données de gestion sont sauvegardées]',
  q'[Une sauvegarde quotidienne est faite et une copie est conservée hors du site.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-05', 'Sauvegardes',
  q'[La restauration est essayée]',
  q'[Un essai de restauration daté et documenté a eu lieu dans les douze derniers mois.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-06', 'Changements',
  q'[Les changements de l'ERP sont autorisés avant mise en service]',
  q'[Chaque changement a une demande, un essai et un accord écrit avant la mise en service.]')
/
insert into controle (reference, domaine, intitule, critere_attendu, separation_taches) values ('C-07', 'Habilitations',
  q'[Les tâches incompatibles sont séparées dans l'ERP]',
  q'[Aucune personne ne peut à elle seule engager et valider une même opération.]', 1)
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-08', 'Exploitation',
  q'[Les actions sensibles sont journalisées]',
  q'[Les créations de comptes et les changements de droits sont tracés et conservés.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-09', 'Sécurité physique',
  q'[L'accès au local serveur est limité]',
  q'[Seules les personnes désignées entrent, et les entrées sont enregistrées.]')
/
insert into controle (reference, domaine, intitule, critere_attendu) values ('C-10', 'Continuité',
  q'[La reprise après incident est préparée]',
  q'[Un plan écrit dit qui fait quoi, dans quel ordre, après une panne majeure.]')
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-01', q'[créer un fournisseur et valider son paiement]', 'FOURNISSEUR_CREER', 'PAIEMENT_VALIDER',
  q'[Un fournisseur fictif peut être créé puis payé par la même personne.]',
  q'[Retirer l'un des deux droits à chaque personne concernée et revoir les paiements passés aux fournisseurs qu'elle a créés.]', 3, 4)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-02', q'[créer une commande et l'approuver]', 'COMMANDE_CREER', 'COMMANDE_APPROUVER',
  q'[Un achat inutile ou de complaisance peut être engagé sans second regard.]',
  q'[Faire approuver chaque commande par une personne qui ne l'a pas saisie.]', 3, 3)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-03', q'[créer une commande et en saisir la réception]', 'COMMANDE_CREER', 'RECEPTION_SAISIR',
  q'[Une livraison jamais reçue peut être déclarée reçue puis payée.]',
  q'[Confier la réception à une personne du magasin qui ne passe pas les commandes.]', 2, 3)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-04', q'[saisir une facture fournisseur et valider son paiement]', 'FACTURE_SAISIR', 'PAIEMENT_VALIDER',
  q'[Une fausse facture peut être enregistrée et payée sans contrôle.]',
  q'[Séparer la saisie comptable des factures de la validation en trésorerie.]', 2, 4)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-05', q'[créer un client et lui accorder un avoir]', 'CLIENT_CREER', 'AVOIR_ACCORDER',
  q'[Un avoir sans motif peut être accordé à un client fictif.]',
  q'[Réserver l'avoir à un responsable qui ne crée pas de clients.]', 2, 3)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-06', q'[encaisser un règlement et accorder un avoir]', 'ENCAISSEMENT_SAISIR', 'AVOIR_ACCORDER',
  q'[Un encaissement peut être détourné puis effacé par un avoir.]',
  q'[Séparer la caisse de l'accord des avoirs.]', 2, 3)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-07', q'[ajuster le stock et valider l'inventaire]', 'STOCK_AJUSTER', 'INVENTAIRE_VALIDER',
  q'[Un manquant de stock peut être effacé par celui qui contrôle l'inventaire.]',
  q'[Faire valider l'inventaire par une personne sans droit d'ajustement.]', 3, 3)
/
insert into regle_conflit (reference, libelle, permission_a, permission_b, risque_type, recommandation_type, probabilite_defaut, impact_defaut)
values ('S-08', q'[créer un employé et valider la paie]', 'EMPLOYE_CREER', 'PAIE_VALIDER',
  q'[Un salarié fictif peut être payé.]',
  q'[Confier la validation de la paie à une personne qui ne crée pas les fiches des employés.]', 2, 4)
/
commit
/
