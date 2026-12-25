# Planning : lots, PERT et Gantt

**Hypothèses :** une seule personne, 10 h par semaine, départ supposé le lundi 28/12/2026, aucune date de fin imposée. Les vacances et les examens ne sont pas comptés.

`[À VÉRIFIER]` avec ton cours : ce document utilise le PERT à potentiels-étapes (les tâches sont sur les arcs) et l'estimation à trois temps.

## Tâches

Durée attendue : `te = (o + 4m + p) / 6`, avec `o` optimiste, `m` probable, `p` pessimiste, en heures.

| Code | Tâche | Lot (phase) | Précédentes | o | m | p | te | Marge totale | Marge libre |
|---|---|---|---|--:|--:|--:|--:|--:|--:|
| A | Cadrage | 0 | aucune | 4 | 6 | 8 | 6 | 0 | 0 |
| B | Maquette de l'écran Constat | 1 | A | 6 | 8 | 16 | 9 | 5 | 0 |
| C | Schéma Oracle et migrations | 2 | A | 8 | 10 | 18 | 11 | 0 | 0 |
| D | Cotation et journal d'audit | 2 | C | 4 | 6 | 14 | 7 | 6 | 0 |
| H | Jeu de données fictives | 2 | C | 4 | 6 | 8 | 6 | 28 | 0 |
| I | Règles et package de détection | 2 | H | 6 | 10 | 20 | 11 | 28 | 17 |
| E | API : connexion, droits, preuves | 3 | C | 8 | 12 | 22 | 13 | 0 | 0 |
| F | Interface : socle et marge | 3 | B | 6 | 10 | 14 | 10 | 5 | 5 |
| G | Tranche mission vers constat | 3 | D, E, F | 14 | 20 | 32 | 21 | 0 | 0 |
| J | Import CSV et propositions | 4 | G, I | 10 | 14 | 24 | 15 | 11 | 11 |
| K | Relecture et recommandations | 5 | G | 8 | 12 | 16 | 12 | 0 | 0 |
| L | Rapport asynchrone | 5 | K | 8 | 12 | 28 | 14 | 0 | 0 |
| M | Finition, README et démo | 6 | J, L | 10 | 16 | 28 | 17 | 0 | 0 |

## Réseau PERT

Chaque nœud est une étape : `numéro · date au plus tôt / date au plus tard`, en heures. Les pointillés sont des tâches fictives (durée nulle). Les traits épais forment le chemin critique.

```mermaid
flowchart LR
  e1(("1 · 0/0"))
  e2(("2 · 6/6"))
  e3(("3 · 15/20"))
  e4(("4 · 17/17"))
  e5(("5 · 24/30"))
  e6(("6 · 23/51"))
  e7(("7 · 30/30"))
  e8(("8 · 51/51"))
  e9(("9 · 51/62"))
  e10(("10 · 63/63"))
  e11(("11 · 77/77"))
  e12(("12 · 94/94"))

  e1 == "A 6" ==> e2
  e2 -- "B 9" --> e3
  e2 == "C 11" ==> e4
  e4 -- "D 7" --> e5
  e5 -. "fictive" .-> e7
  e4 == "E 13" ==> e7
  e3 -- "F 10" --> e7
  e4 -- "H 6" --> e6
  e6 -- "I 11" --> e9
  e7 == "G 21" ==> e8
  e8 -. "fictive" .-> e9
  e9 -- "J 15" --> e11
  e8 == "K 12" ==> e10
  e10 == "L 14" ==> e11
  e11 == "M 17" ==> e12
```

**Chemin critique : A, C, E, G, K, L, M = 94 h.**

## Pourquoi le projet dure 152 h et pas 94 h

Le PERT suppose que des tâches parallèles peuvent avancer en même temps. Seul, c'est impossible : les tâches se font l'une après l'autre.

- **94 h** : durée logique minimale, avec assez de personnes.
- **152 h** : somme de toutes les durées, donc la durée réelle pour une personne, soit environ 15 semaines.
- **165 h** (environ 16,5 semaines) : durée non dépassée avec 95 % de chances. Écart-type de 7,6 h, calculé avec `σ² = Σ ((p − o) / 6)²`. C'est une approximation : elle suppose des tâches indépendantes, et des retards qui se suivent la rendraient optimiste.

Le chemin critique reste utile : il montre quelles tâches bloquent le plus de travail derrière elles.

## Gantt à une personne

Les tâches suivent l'ordre des phases. Les tâches du chemin critique sont marquées.

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %d/%m
  section Phase 0
  A Cadrage                  :crit, a, 2026-12-28, 2027-01-01
  section Phase 1
  B Maquette Constat         :b, 2027-01-01, 2027-01-07
  section Phase 2
  C Schéma et migrations     :crit, c, 2027-01-07, 2027-01-15
  D Cotation et journal      :d, 2027-01-15, 2027-01-20
  H Données fictives         :h, 2027-01-20, 2027-01-24
  I Détection des conflits   :i, 2027-01-24, 2027-02-01
  section Phase 3
  E API socle                :crit, e, 2027-02-01, 2027-02-10
  F Interface socle          :f, 2027-02-10, 2027-02-17
  G Tranche complète         :crit, g, 2027-02-17, 2027-03-04
  section Phase 4
  J Import et propositions   :j, 2027-03-04, 2027-03-14
  section Phase 5
  K Relecture et suivi       :crit, k, 2027-03-14, 2027-03-23
  L Rapport asynchrone       :crit, l, 2027-03-23, 2027-04-01
  section Phase 6
  M Finition et démo         :crit, m, 2027-04-01, 2027-04-13
```

## Jalons

| Fin de phase | Date prévue | Livrable vérifiable |
|---|---|---|
| 0 | 01/01/2027 | Documents de cadrage |
| 1 | 07/01/2027 | Page « Constat » validée |
| 2 | 01/02/2027 | Base installée, tests PL/SQL réussis |
| 3 | 04/03/2027 | Parcours connexion vers constat |
| 4 | 14/03/2027 | 7 conflits trouvés, 0 faux positif |
| 5 | 01/04/2027 | Rapport PDF produit par le worker |
| 6 | 13/04/2027 | Démonstration de 5 minutes |
