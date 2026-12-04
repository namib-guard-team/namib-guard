import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import LithaLoader, {
  DEFAULT_MESSAGES,
  DRINKS,
  clampProgress,
  computeLevels,
  indeterminateProgress,
} from '../src/litha-loader.js';

const part = (loader, name) => loader.root.querySelector(`[data-part="${name}"]`);
const hidden = (loader, name) => part(loader, name).classList.contains('litha-hidden');

describe('fonctions de calcul', () => {
  it('borne la progression entre 0 et 100', () => {
    expect(clampProgress(-5)).toBe(0);
    expect(clampProgress(42)).toBe(42);
    expect(clampProgress(180)).toBe(100);
    expect(clampProgress('30')).toBe(30);
  });

  it('refuse une progression qui n’est pas un nombre', () => {
    expect(clampProgress(undefined)).toBeNull();
    expect(clampProgress('abc')).toBeNull();
    expect(clampProgress(Number.NaN)).toBeNull();
  });

  it('simule une durée inconnue sans jamais atteindre 90 %', () => {
    expect(indeterminateProgress(0, 7000)).toBe(0);
    expect(indeterminateProgress(-10, 7000)).toBe(0);
    const early = indeterminateProgress(2000, 7000);
    const late = indeterminateProgress(60000, 7000);
    expect(early).toBeGreaterThan(0);
    expect(late).toBeGreaterThan(early);
    expect(late).toBeLessThan(90);
  });

  it('remplit un espresso uniquement de café', () => {
    const empty = computeLevels('espresso', 0);
    const full = computeLevels('espresso', 100);
    expect(empty.coffee).toBe(0);
    expect(full.coffee).toBeGreaterThan(0);
    expect(full.milk).toBe(0);
    expect(full.foam).toBe(false);
  });

  it('remplit un cappuccino de café puis de lait mousseux', () => {
    const half = computeLevels('cappuccino', 30);
    const full = computeLevels('cappuccino', 100);
    expect(half.milk).toBe(0);
    expect(half.foam).toBe(false);
    expect(full.milk).toBeGreaterThan(0);
    expect(full.foam).toBe(true);
  });

  it('propose trois boissons', () => {
    expect(Object.keys(DRINKS)).toEqual(['espresso', 'long', 'cappuccino']);
  });
});

describe('LithaLoader', () => {
  let loader;

  beforeEach(() => {
    vi.useFakeTimers();
    document.body.innerHTML = '<button id="origin">Charger</button>';
  });

  afterEach(() => {
    loader?.destroy();
    vi.useRealTimers();
  });

  it('refuse une boisson inconnue', () => {
    expect(() => new LithaLoader({ drink: 'the' })).toThrow('Boisson inconnue');
  });

  it('ouvre une fenêtre modale accessible', () => {
    loader = new LithaLoader().start({ progress: 0 });
    const dialog = part(loader, 'dialog');
    expect(loader.root.hidden).toBe(false);
    expect(dialog.getAttribute('role')).toBe('dialog');
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('Votre café se prépare');
    expect(document.activeElement).toBe(dialog);
  });

  it('suit une progression réelle de 0 à 100 %', () => {
    loader = new LithaLoader().start({ progress: 10 });
    loader.setProgress(45);
    const bar = part(loader, 'bar');
    expect(bar.getAttribute('aria-valuenow')).toBe('45');
    expect(part(loader, 'percent').textContent).toBe('45 %');
    expect(part(loader, 'fill').style.width).toBe('45%');
    expect(hidden(loader, 'streams')).toBe(false);
    expect(Number(part(loader, 'coffee').getAttribute('height'))).toBeGreaterThan(0);
  });

  it('ignore une progression invalide', () => {
    loader = new LithaLoader().start({ progress: 20 });
    loader.setProgress('n’importe quoi');
    expect(part(loader, 'percent').textContent).toBe('20 %');
  });

  it('gère une durée inconnue sans afficher de faux pourcentage', () => {
    loader = new LithaLoader({ tickInterval: 50 }).start();
    vi.advanceTimersByTime(3000);
    const bar = part(loader, 'bar');
    expect(loader.state).toBe('indeterminate');
    expect(bar.hasAttribute('aria-valuenow')).toBe(false);
    expect(bar.getAttribute('aria-valuetext')).toBe('Chargement en cours');
    expect(part(loader, 'percent').textContent).toBe('…');
    expect(loader.progress).toBeGreaterThan(0);
    expect(loader.progress).toBeLessThan(90);
  });

  it('passe en progression réelle si setProgress est appelé pendant une durée inconnue', () => {
    loader = new LithaLoader().start();
    loader.setProgress(60);
    expect(loader.state).toBe('determinate');
    expect(part(loader, 'percent').textContent).toBe('60 %');
  });

  it('affiche le café prêt à 100 % et appelle onReady', () => {
    const onReady = vi.fn();
    loader = new LithaLoader({ onReady }).start({ progress: 0 });
    loader.setProgress(100);
    expect(loader.state).toBe('ready');
    expect(onReady).toHaveBeenCalledOnce();
    expect(part(loader, 'message').textContent).toBe('Votre café est prêt');
    expect(part(loader, 'close-action').hidden).toBe(false);
    expect(document.activeElement).toBe(part(loader, 'close-action'));
    expect(hidden(loader, 'streams')).toBe(true);
    expect(hidden(loader, 'drops')).toBe(false);
    expect(hidden(loader, 'vapor')).toBe(false);
  });

  it('ne modifie plus la progression une fois le café prêt', () => {
    loader = new LithaLoader().start({ progress: 0 });
    loader.stop();
    loader.setProgress(10);
    expect(loader.progress).toBe(100);
  });

  it('se ferme avec le bouton Déguster et rend le focus', () => {
    const origin = document.getElementById('origin');
    origin.focus();
    const onClose = vi.fn();
    loader = new LithaLoader({ onClose }).start({ progress: 0 });
    loader.stop();
    part(loader, 'close-action').click();
    expect(loader.root.hidden).toBe(true);
    expect(onClose).toHaveBeenCalledOnce();
    expect(document.activeElement).toBe(origin);
  });

  it('se ferme avec la croix et la touche Échap', () => {
    loader = new LithaLoader().start();
    loader.root.querySelector('.litha-close').click();
    expect(loader.state).toBe('closed');
    loader.start();
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    expect(loader.state).toBe('closed');
  });

  it('ignore la touche Échap si closeOnEscape est désactivé', () => {
    loader = new LithaLoader({ closeOnEscape: false }).start();
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    expect(loader.state).toBe('indeterminate');
  });

  it('peut se fermer tout seul quand le café est prêt', () => {
    loader = new LithaLoader({ closeOnReady: true }).start({ progress: 0 });
    loader.stop();
    expect(loader.state).toBe('closed');
  });

  it('fait tourner des messages humoristiques', () => {
    loader = new LithaLoader({ messageInterval: 1000 }).start({ progress: 0 });
    const message = part(loader, 'message');
    expect(message.textContent).toBe(DEFAULT_MESSAGES[0]);
    vi.advanceTimersByTime(1000);
    expect(message.textContent).toBe(DEFAULT_MESSAGES[1]);
  });

  it('accepte des messages, textes et couleurs personnalisés', () => {
    loader = new LithaLoader({
      title: 'Synchronisation du QG',
      messages: ['Connexion au satellite…'],
      readyText: 'Données à jour',
      closeText: 'Continuer',
      colors: { primary: '#123456' },
    }).start({ progress: 0 });
    expect(loader.root.querySelector('.litha-title').textContent).toBe('Synchronisation du QG');
    expect(part(loader, 'message').textContent).toBe('Connexion au satellite…');
    expect(loader.root.style.getPropertyValue('--litha-primary')).toBe('#123456');
    loader.stop();
    expect(part(loader, 'message').textContent).toBe('Données à jour');
    expect(part(loader, 'close-action').textContent).toBe('Continuer');
  });

  it('accepte une liste de messages vide', () => {
    loader = new LithaLoader({ messages: [] }).start({ progress: 0 });
    expect(part(loader, 'message').textContent).toBe('');
  });

  it('n’interprète jamais les messages comme du HTML', () => {
    loader = new LithaLoader({ messages: ['<img src=x onerror=alert(1)>'] }).start();
    expect(part(loader, 'message').querySelector('img')).toBeNull();
  });

  it('dessine un cappuccino avec mousse, buse vapeur et cœur final', () => {
    loader = new LithaLoader({ drink: 'cappuccino' }).start({ progress: 0 });
    loader.setProgress(70);
    expect(hidden(loader, 'wand')).toBe(false);
    expect(hidden(loader, 'tiger')).toBe(true);
    expect(part(loader, 'top').getAttribute('fill')).toContain('foam');
    loader.stop();
    expect(hidden(loader, 'heart')).toBe(false);
  });

  it('change de boisson et de verre', () => {
    loader = new LithaLoader().start({ progress: 50 });
    const before = part(loader, 'glass').getAttribute('d');
    loader.setDrink('long');
    expect(part(loader, 'glass').getAttribute('d')).not.toBe(before);
    expect(() => loader.setDrink('soda')).toThrow('Boisson inconnue');
  });

  it('peut changer de boisson avant d’être affiché', () => {
    loader = new LithaLoader();
    expect(loader.setDrink('long').options.drink).toBe('long');
  });

  it('respecte la préférence de réduction des animations', () => {
    window.matchMedia = vi.fn().mockReturnValue({ matches: true });
    loader = new LithaLoader().start();
    expect(loader.root.classList.contains('litha-reduced-motion')).toBe(true);
    delete window.matchMedia;
  });

  it('se monte dans un conteneur choisi', () => {
    const container = document.createElement('section');
    document.body.append(container);
    loader = new LithaLoader({ container }).start();
    expect(container.contains(loader.root)).toBe(true);
  });

  it('garde des identifiants uniques entre deux loaders', () => {
    const a = new LithaLoader().start();
    const b = new LithaLoader().start();
    expect(a.id).not.toBe(b.id);
    a.destroy();
    b.destroy();
  });

  it('supprime le loader du DOM avec destroy', () => {
    loader = new LithaLoader().start();
    const root = loader.root;
    loader.destroy();
    expect(document.body.contains(root)).toBe(false);
    expect(loader.root).toBeNull();
  });

  it('ignore stop et close avant le démarrage', () => {
    loader = new LithaLoader();
    expect(loader.stop()).toBe(loader);
    expect(loader.close()).toBe(loader);
    expect(loader.setProgress(10).state).toBe('determinate');
  });
});
