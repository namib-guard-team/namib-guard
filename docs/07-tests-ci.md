# Tests et intégration continue

Le contrôle GitHub Actions et le pipeline GitLab exécutent les tests sur les demandes de fusion et lors des mises à jour de `develop` et de `main`.

## API FastAPI

Avec Python 3.12 et un environnement virtuel actif, lance ces commandes depuis la racine du dépôt.

```bash
cd backend
python -m pip install -r requirements.txt
python -m pytest --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml
```

Pytest produit le rapport Cobertura `backend/coverage.xml`.

## Frontend React

Avec Node.js 22.12+ ou 24 LTS, lance ces commandes depuis la racine du dépôt.

```bash
cd frontend
npm ci
npm run test:coverage
npm run build
```

Vitest produit `frontend/coverage/lcov.info` pour SonarCloud et `frontend/coverage/cobertura-coverage.xml` pour GitLab. Le build vérifie aussi le typage TypeScript. Les rapports sont téléchargeables depuis les tâches de CI.

## Serveur MCP

Le job GitHub Actions « MCP tests » vérifie le démarrage du serveur, les outils
de lecture et la confirmation de la création de tâches. Depuis la racine du dépôt,
utilise un environnement virtuel Python 3.12 dédié :

```bash
python -m pip install -r mcp-server/requirements.txt
python -m unittest discover -s mcp-server
```

## Mettre à jour le verrou Python de GitHub Actions

Après une modification de `backend/requirements.txt`, régénère le fichier verrouillé avec uv depuis le dossier `backend`, puis inclus les deux fichiers dans le même commit.

```bash
uv pip compile requirements.txt --universal --python-version 3.12 --generate-hashes --only-binary :all: --output-file requirements-ci.txt
```
