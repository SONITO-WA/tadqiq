# Tadqiq (تدقيق)

Application web qui accompagne une mission d'audit de système d'information, de la preuve au rapport.

**Règle du produit : aucun constat sans preuve.** Chaque recommandation remonte à son constat, à son contrôle et à ses preuves. La base de données elle-même refuse un constat sans preuve.

![Écran « Constat » avec sa marge de références](docs/captures/constat-1440.png)

## Ce que fait la version 1

- Trois rôles : chef de mission, auditeur, audité (qui ne voit que ses recommandations).
- Mission, évaluation des contrôles, preuves avec empreinte SHA-256 revérifiable.
- Import CSV des droits d'un ERP et détection des cumuls interdits : l'outil propose, l'auditeur décide.
- Constats cotés (probabilité × impact), relecture, suivi des recommandations.
- Rapport PDF produit en arrière-plan par un worker.

Les données de démonstration sont **fictives** (voir [docs/jeu-de-donnees.md](docs/jeu-de-donnees.md)).

## Installation sous Windows

### Prérequis

- Oracle Database 21c XE, démarré (service `XEPDB1` sur le port 1521).
- Python 3.13 (version testée).
- Node.js 22 (version testée).
- Git.

L'installation crée **seulement** les comptes `TADQIQ` et `TADQIQ_APP`. Elle ne supprime rien et ne touche à aucun autre schéma.

### 1. Récupérer le code et les dépendances (PowerShell)

```powershell
git clone https://github.com/SONITO-WA/tadqiq.git
cd tadqiq
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r api\requirements-dev.txt
cd web
npm ci
npm run build
cd ..
```

Si PowerShell refuse d'activer l'environnement : `Set-ExecutionPolicy -Scope Process RemoteSigned`, puis recommencer.

### 2. Créer la base

```powershell
cd api
python -m tadqiq.installer
python -m tadqiq.demo
```

Le mot de passe `SYSTEM` d'Oracle est demandé une fois et n'est pas enregistré. Les autres mots de passe sont tirés au hasard et écrits dans le fichier `.env` à la racine (jamais envoyé dans Git). Le mot de passe des comptes de démonstration est la valeur de `DEMO_MDP`.

### 3. Lancer (trois fenêtres PowerShell)

Dans les deux premières, activer `.venv` puis aller dans `api`.

```powershell
python -m uvicorn tadqiq.main:application --port 8000
```

```powershell
python -m tadqiq.worker
```

```powershell
cd web
npm run start
```

Ouvrir <http://localhost:3000>.

| Compte | Rôle |
|---|---|
| `chef@demo.test` | Chef de mission |
| `auditeur@demo.test`, `auditrice@demo.test` | Auditeurs |
| `audite@demo.test`, `audite2@demo.test` | Audités |

Le [script de démonstration](docs/demo.md) dure 5 minutes.

## Tests

Les tests vident leur propre schéma, `TADQIQ_TEST`, jamais celui de l'application.

```powershell
cd api
python -m tadqiq.installer --test
python -m pytest
```

Parcours complet dans un navigateur (la base de démonstration doit exister) :

```powershell
cd web
npx playwright install chromium
npm run types
npm run e2e
```

## Organisation

| Dossier | Contenu |
|---|---|
| `db/migrations` | Tables, packages PL/SQL, triggers, vues, droits, référentiel. Fichiers numérotés. |
| `api/tadqiq` | API FastAPI : `routes` → `services` → `repositories`. Worker et mise en page du PDF. |
| `web/src` | Interface Next.js (TypeScript strict, CSS à variables). |
| `donnees` | Export ERP fictif. |
| `docs` | Exigences, UML, modèle de données, PERT, risques, décisions, soutenance. |

## Limites connues de la version 1

- Prévue pour un poste local en HTTP. En production : HTTPS, cookie `Secure`, limite des tentatives de connexion.
- Pas d'écran de gestion des comptes : ils sont créés par script.
- Le PDF utilise les polices standard : un texte écrit en arabe n'y apparaît pas.
- Un administrateur Oracle peut toujours contourner le journal d'audit.
- L'installation sous Windows décrite ici n'a pas encore été essayée sur un PC Windows.
