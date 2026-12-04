# namib-guard-litha-loader

Indicateur de chargement en fenêtre modale : une machine expresso aux couleurs de **Litha Espresso** remplit un verre de café pendant que votre application charge. Quand le chargement est terminé, le café est prêt et la fenêtre peut se fermer.

Composant écrit en **JavaScript et CSS natifs**, sans aucune dépendance, utilisable avec ou sans framework (React, Vue, Angular, page HTML simple).

Réalisé par l'équipe SUNNY pour le défi **Litha Coffee Loading** de la Nuit de l'Info 2026, et intégré à l'application NAMIB GUARD.

## Fonctionnalités

- Fenêtre modale avec une machine expresso animée : manomètre, voyant, porte-filtre, buse vapeur, grille d'égouttage.
- Café qui coule et verre qui se remplit, crème dorée en surface, vapeur quand le café est prêt.
- **Progression réelle** de 0 à 100 %, ou **chargement à durée inconnue**.
- Démarrage, mise à jour, arrêt et fermeture depuis JavaScript.
- Trois boissons : espresso, café long et cappuccino (avec mousse de lait et cœur final).
- Messages humoristiques pendant l'attente, entièrement personnalisables.
- Couleurs, textes et comportement personnalisables.
- Accessible : rôle `dialog`, barre de progression lue par les lecteurs d'écran, fermeture au clavier (Échap), retour du focus à l'élément d'origine.
- Respecte la préférence `prefers-reduced-motion` : les animations s'arrêtent, la progression reste visible.
- Responsive, du téléphone à l'écran de bureau.
- Testé : 30 tests Vitest, 100 % de couverture.
- Léger : environ 12 kB compressé, sans dépendance.

## Installation

```bash
npm install namib-guard-litha-loader
```

## Utilisation rapide

```js
import LithaLoader from 'namib-guard-litha-loader';
import 'namib-guard-litha-loader/style.css';

const loader = new LithaLoader();

// Chargement à durée inconnue
loader.start();

// ... quand le chargement est terminé
loader.stop(); // le café est prêt, le bouton « Déguster » apparaît
```

### Avec une progression réelle

```js
const loader = new LithaLoader({ drink: 'long' });
loader.start({ progress: 0 });

loader.setProgress(25);
loader.setProgress(70);
loader.setProgress(100); // à 100 %, le café est prêt automatiquement
```

### Exemple avec un vrai téléchargement

```js
async function telecharger(url) {
  const loader = new LithaLoader({ closeOnReady: true }).start();
  const response = await fetch(url);
  const total = Number(response.headers.get('Content-Length'));
  if (!total) {
    const data = await response.blob();
    loader.stop();
    return data;
  }
  loader.start({ progress: 0 });
  const reader = response.body.getReader();
  const chunks = [];
  let received = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
    received += value.length;
    loader.setProgress((received / total) * 100);
  }
  return new Blob(chunks);
}
```

### Sans outil de build

```html
<link rel="stylesheet" href="https://unpkg.com/namib-guard-litha-loader/src/litha-loader.css">
<script type="module">
  import LithaLoader from 'https://unpkg.com/namib-guard-litha-loader/src/litha-loader.js';
  new LithaLoader().start();
</script>
```

## API

### `new LithaLoader(options)`

Crée un loader. Rien n'est ajouté à la page tant que `start()` n'est pas appelé.

| Option | Type | Par défaut | Rôle |
|---|---|---|---|
| `drink` | `'espresso'`, `'long'` ou `'cappuccino'` | `'espresso'` | Boisson préparée |
| `title` | texte | `'Votre café se prépare'` | Titre de la fenêtre |
| `subtitle` | texte | `'Litha Espresso · made with respect'` | Sous-titre |
| `messages` | liste de textes | messages humoristiques | Messages affichés à tour de rôle pendant l'attente |
| `messageInterval` | millisecondes | `2200` | Durée d'affichage de chaque message |
| `readyText` | texte | `'Votre café est prêt'` | Message affiché à la fin |
| `closeText` | texte | `'Déguster'` | Texte du bouton de fermeture final |
| `indeterminateDuration` | millisecondes | `7000` | Vitesse de remplissage en mode durée inconnue |
| `closeOnEscape` | booléen | `true` | Fermeture avec la touche Échap |
| `closeOnReady` | booléen | `false` | Fermeture automatique quand le café est prêt |
| `colors` | objet | couleurs Litha | Couleurs personnalisées (voir plus bas) |
| `container` | élément HTML | `document.body` | Élément dans lequel la fenêtre est ajoutée |
| `onReady` | fonction | aucune | Appelée quand le café est prêt |
| `onClose` | fonction | aucune | Appelée à la fermeture |

### Méthodes

| Méthode | Effet |
|---|---|
| `start()` | Ouvre la fenêtre en mode **durée inconnue** : le verre se remplit de plus en plus lentement, sans jamais déborder, et aucun faux pourcentage n'est affiché. |
| `start({ progress: 0 })` | Ouvre la fenêtre en mode **progression réelle**. |
| `setProgress(valeur)` | Met à jour la progression (0 à 100). Les valeurs hors limites sont ramenées entre 0 et 100, les valeurs non numériques sont ignorées. À 100, le café est prêt. |
| `stop()` | Termine le chargement : verre plein, vapeur, bouton de fermeture. |
| `close()` | Ferme la fenêtre et rend le focus à l'élément qui l'avait avant. |
| `setDrink(boisson)` | Change la boisson. |
| `destroy()` | Retire complètement le loader de la page. |

Toutes les méthodes sauf `destroy()` renvoient le loader : on peut les enchaîner (`new LithaLoader().start()`).

La propriété `state` indique l'état courant : `idle`, `indeterminate`, `determinate`, `ready` ou `closed`.

## Personnalisation

### Textes et messages

```js
new LithaLoader({
  title: 'Synchronisation avec le QG',
  messages: ['Connexion au satellite…', 'Réception des mesures…'],
  readyText: 'Données à jour',
  closeText: 'Continuer',
});
```

Les textes sont toujours insérés comme du texte brut : un message contenant du HTML ne sera jamais interprété.

### Couleurs

Passez les couleurs à l'option `colors`, ou redéfinissez les variables CSS correspondantes sur `.litha-overlay`.

| Clé dans `colors` | Variable CSS | Rôle |
|---|---|---|
| `primary` | `--litha-primary` | Carrosserie, logo, barre et bouton |
| `body-light` / `body-dark` | `--litha-body-light` / `--litha-body-dark` | Reflets de la carrosserie |
| `bg-top` / `bg-bottom` | `--litha-bg-top` / `--litha-bg-bottom` | Fond de l'illustration |
| `surface` | `--litha-surface` | Fond de la fenêtre |
| `text` / `text-muted` | `--litha-text` / `--litha-text-muted` | Textes |
| `track` | `--litha-track` | Fond de la barre de progression |
| `overlay` | `--litha-overlay` | Voile derrière la fenêtre |

```js
new LithaLoader({ colors: { primary: '#7a3e14', surface: '#ffffff' } });
```

## Accessibilité

- La fenêtre a le rôle `dialog` avec `aria-modal="true"` et un titre associé.
- La barre de progression a le rôle `progressbar`. En mode progression réelle, `aria-valuenow` donne le pourcentage. En mode durée inconnue, `aria-valuetext` indique « Chargement en cours ».
- Les messages sont annoncés par les lecteurs d'écran (`aria-live="polite"`).
- Le focus est placé dans la fenêtre à l'ouverture, sur le bouton « Déguster » à la fin, puis rendu à l'élément d'origine à la fermeture.
- La touche Échap ferme la fenêtre.
- Boutons d'au moins 40 px de haut, contrastes élevés.
- Si l'utilisateur a demandé moins d'animations (`prefers-reduced-motion: reduce`), le café ne coule plus et la vapeur ne bouge plus. Le niveau du verre, la barre et les textes continuent d'indiquer l'avancement.

## Démonstration

Une page de démonstration se trouve dans `demo/index.html`. Pour la lancer en local depuis le dossier du paquet :

```bash
python -m http.server 8080
```

Puis ouvrez `http://localhost:8080/demo/` dans le navigateur.

## Tests

```bash
npm ci
npm test               # 30 tests
npm run test:coverage  # rapport de couverture (LCOV)
```

## Licence

MIT
