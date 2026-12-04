# Frontend NAMIB GUARD

Le frontend utilise React, TypeScript, Vite et Tailwind CSS.

## Démarrer en local

Utilise Node.js 22.13+ sur la branche 22 ou Node.js 24 LTS pour installer les outils de développement, dont ESLint. Depuis la racine du dépôt, lance ces commandes.

```bash
cd frontend
npm ci
npm run dev
```

Ouvre l’adresse affichée par Vite, généralement `http://localhost:5173`.

## Vérifier et prévisualiser le build

```bash
npm run build
npm run preview
```

Le build vérifie les types avant de produire les fichiers dans `dist/`.

## Organisation des fichiers

- `src/main.tsx` monte React. `src/App.tsx` assemble les pages de l’application.
- `src/pages/` compose les écrans. `src/components/` contient les éléments réutilisables, alimentés par leurs propriétés.
- `src/data/` contient les contenus statiques, comme le texte d’accueil. Les mesures de mission proviendront des services reliés aux contrats API.
- `src/domain/` accueillera les types et règles métier indépendants de React et du réseau. `src/services/` accueillera les appels API et les adaptateurs de réponses. Ces dossiers seront créés avec leur premier usage.
- `tests/` contient les tests du frontend, séparés des sources. Les jeux de données propres aux tests resteront dans ce dossier.

Les pages peuvent assembler les composants, les services et le domaine. Les composants de présentation reçoivent leurs données par propriétés. Les services peuvent utiliser les types du domaine, tandis que le domaine reste indépendant de l’interface et des services.

## Vérifier le code et la couverture

Depuis `frontend/`, lance les commandes suivantes.

```bash
npm run lint
npm run test
npm run test:coverage
```

Les tests Vitest utilisent Testing Library et jsdom pour vérifier l’accueil et le montage de React. La couverture inclut les sources TypeScript de `src/` et produit le rapport `coverage/lcov.info` pour SonarCloud.

Les pipelines GitHub Actions et GitLab CI exécutent automatiquement `npm run test:coverage` puis `npm run build` sur les demandes de fusion et lors des mises à jour de `develop` ou `main`. Vitest découvre les tests dans `tests/` via la même configuration en local et en CI.

Les variables de la charte NG-005 sont déclarées dans `src/index.css` et disponibles dans les classes utilitaires Tailwind. Barlow et Inter sont les familles prévues, avec repli sur les polices système.
