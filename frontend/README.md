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

Le cockpit lit le backend FastAPI sur le port 8000 en développement et en prévisualisation. Démarre le backend avec sa configuration de démonstration pour utiliser le jeton explorateur public préconfiguré. Pour une instance séparée, renseigne `VITE_API_URL` avec l’origine du backend et configure les origines autorisées côté serveur. En production, une origine commune peut relayer `/api` et `/ws`. Saisis un autre jeton explorateur dans « Accès à l’API » si nécessaire. Il reste en mémoire pendant la session.

Le cockpit utilise les relevés validés des routes `/dashboard` et `/resources`, et obtient la météo via `/weather`. Les événements WebSocket déclenchent une actualisation de ces relevés. Un intervalle de dix secondes assure la reprise des lectures si le flux tombe. La courbe représente les relevés reçus pendant la session. Le fond de carte OpenStreetMap requiert un accès réseau. En démonstration, le SOS est enregistré côté serveur pour le QG de démonstration.

## Vérifier et prévisualiser le build

```bash
npm run build
npm run preview
```

Le build vérifie les types avant de produire les fichiers dans `dist/`.

## Organisation des fichiers

- `src/main.tsx` monte React. `src/App.tsx` assemble les pages de l’application.
- `src/pages/` compose les écrans. `src/components/` contient les éléments réutilisables, alimentés par leurs propriétés.
- `src/data/` contient les contenus statiques, comme le texte d’accueil. Les mesures de mission proviennent des services reliés aux contrats API.
- `src/types/` contient les contrats TypeScript. `src/domain/` traite la validité des mesures et l’historique indépendant de React. `src/services/` contient les appels API et les connexions aux flux. `src/hooks/` relie ces services au cycle de vie React.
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

## Démonstration et mode hors connexion

Démarre FastAPI sur le port 8000 en mode démonstration. La navigation donne accès au cockpit, aux missions, à Data Detective, au QG et au laboratoire de résilience. Le QG propose un accès superviseur de démonstration. Pour un déploiement avec des jetons configurés côté API, saisis les jetons dans « Accès API ».

Construis puis prévisualise l’application pour tester le service worker. La copie IndexedDB concerne le cockpit simulé et les check-lists de démonstration. Les jetons et les alertes ne sont pas stockés. En cas de coupure, la copie reste datée et les écritures sont désactivées. Le fond de carte externe requiert une connexion.

Lance les parcours navigateur avec npm run build puis npm run test:e2e. Playwright utilise Chromium par défaut. La variable PW_CHANNEL permet de sélectionner un navigateur Chromium déjà installé, comme msedge.
