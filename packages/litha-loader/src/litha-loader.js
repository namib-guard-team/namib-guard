/**
 * Litha Loader : indicateur de chargement en fenêtre modale.
 * Une machine expresso Litha remplit un verre au rythme du chargement.
 * JavaScript natif, aucune dépendance.
 */

import { DRINKS, GLASS_BOTTOM, machineSvg } from './machine.js';

export const DEFAULT_MESSAGES = [
  'Mouture fraîche en cours…',
  'Montée en pression à 9 bars…',
  'Les grains ont voyagé en voilier-cargo…',
  'Extraction d’une crème bien épaisse…',
  'Un bon café ne se presse pas…',
  'Le serveur prend aussi sa pause…',
];

const DEFAULTS = {
  drink: 'espresso',
  title: 'Votre café se prépare',
  subtitle: 'Litha Espresso · made with respect',
  readyText: 'Votre café est prêt',
  closeText: 'Déguster',
  messages: DEFAULT_MESSAGES,
  messageInterval: 2200,
  tickInterval: 60,
  indeterminateDuration: 7000,
  closeOnEscape: true,
  closeOnReady: false,
  colors: {},
  container: null,
  onClose: null,
  onReady: null,
};

let instanceCount = 0;

/** Borne une valeur entre 0 et 100. Retourne null si la valeur n'est pas un nombre. */
export function clampProgress(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return null;
  return Math.min(100, Math.max(0, number));
}

/** Progression simulée d'un chargement à durée inconnue : monte vite puis ralentit, sans jamais atteindre 90 %. */
export function indeterminateProgress(elapsedMs, durationMs) {
  if (elapsedMs <= 0) return 0;
  return 90 * (1 - Math.exp(-elapsedMs / durationMs));
}

/** Hauteurs du café et du lait dans le verre (en unités SVG) pour une progression donnée. */
export function computeLevels(drinkKey, progress) {
  const drink = DRINKS[drinkKey];
  const capacity = GLASS_BOTTOM - drink.top - 8;
  const ratio = progress / 100;
  if (drink.milkShare === 0) {
    return { coffee: ratio * capacity, milk: 0, foam: false };
  }
  const coffeePhase = 0.45;
  const coffee = Math.min(ratio / coffeePhase, 1) * capacity * drink.coffeeShare;
  const milk = Math.max(0, (ratio - coffeePhase) / (1 - coffeePhase)) * capacity * drink.milkShare;
  return { coffee, milk, foam: ratio > coffeePhase };
}

export class LithaLoader {
  constructor(options = {}) {
    if (options.drink && !DRINKS[options.drink]) {
      throw new Error(`Boisson inconnue : ${options.drink}. Valeurs possibles : ${Object.keys(DRINKS).join(', ')}`);
    }
    this.options = { ...DEFAULTS, ...options, colors: { ...options.colors } };
    this.id = `litha-${++instanceCount}`;
    this.state = 'idle'; // idle | determinate | indeterminate | ready | closed
    this.progress = 0;
    this.messageIndex = 0;
    this.timers = [];
    this.previousFocus = null;
    this.onKeydown = this.onKeydown.bind(this);
    this.root = null;
  }

  /** Démarre le loader. Sans `progress`, la durée est inconnue (mode indéterminé). */
  start({ progress } = {}) {
    this.ensureMounted();
    this.clearTimers();
    this.startedAt = Date.now();
    const initial = clampProgress(progress);
    this.state = initial === null ? 'indeterminate' : 'determinate';
    this.progress = initial ?? 0;
    this.open();
    this.showNextMessage();
    this.timers.push(setInterval(() => this.showNextMessage(), this.options.messageInterval));
    if (this.state === 'indeterminate') {
      this.timers.push(setInterval(() => this.tick(), this.options.tickInterval));
    }
    this.render();
    return this;
  }

  /** Met à jour la progression réelle (0 à 100). À 100 %, le café est prêt. */
  setProgress(value) {
    const next = clampProgress(value);
    if (next === null || this.state === 'closed' || this.state === 'ready') return this;
    if (this.state !== 'determinate') this.start({ progress: next });
    this.progress = next;
    if (next >= 100) return this.stop();
    this.render();
    return this;
  }

  /** Termine le chargement : le verre est plein et le bouton de fermeture apparaît. */
  stop() {
    if (!this.root || this.state === 'closed') return this;
    this.clearTimers();
    this.state = 'ready';
    this.progress = 100;
    this.render();
    this.part('close-action').focus();
    this.options.onReady?.();
    if (this.options.closeOnReady) this.close();
    return this;
  }

  /** Ferme la fenêtre et rend le focus à l'élément actif avant l'ouverture. */
  close() {
    if (!this.root || this.state === 'closed') return this;
    this.clearTimers();
    this.state = 'closed';
    this.root.hidden = true;
    document.removeEventListener('keydown', this.onKeydown);
    this.previousFocus?.focus?.();
    this.options.onClose?.();
    return this;
  }

  /** Change la boisson (espresso, long, cappuccino). */
  setDrink(drink) {
    if (!DRINKS[drink]) throw new Error(`Boisson inconnue : ${drink}`);
    this.options.drink = drink;
    if (this.root) this.render();
    return this;
  }

  /** Supprime complètement le loader du DOM. */
  destroy() {
    this.clearTimers();
    document.removeEventListener('keydown', this.onKeydown);
    this.root?.remove();
    this.root = null;
    this.state = 'idle';
  }

  // ---- Interne -----------------------------------------------------

  tick() {
    this.progress = indeterminateProgress(Date.now() - this.startedAt, this.options.indeterminateDuration);
    this.render();
  }

  showNextMessage() {
    const { messages } = this.options;
    if (!messages.length) return;
    this.part('message').textContent = messages[this.messageIndex % messages.length];
    this.messageIndex += 1;
  }

  clearTimers() {
    this.timers.forEach(clearInterval);
    this.timers = [];
  }

  open() {
    if (this.root.hidden) this.previousFocus = document.activeElement;
    this.root.hidden = false;
    document.addEventListener('keydown', this.onKeydown);
    this.part('dialog').focus();
  }

  onKeydown(event) {
    if (event.key === 'Escape' && this.options.closeOnEscape) this.close();
  }

  part(name) {
    return this.root.querySelector(`[data-part="${name}"]`);
  }

  ensureMounted() {
    if (this.root) return;
    const root = document.createElement('div');
    root.className = 'litha-overlay';
    root.hidden = true;
    const prefersReduced = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) root.classList.add('litha-reduced-motion');
    Object.entries(this.options.colors).forEach(([key, value]) => root.style.setProperty(`--litha-${key}`, value));

    const dialog = document.createElement('div');
    dialog.className = 'litha-dialog';
    dialog.dataset.part = 'dialog';
    dialog.tabIndex = -1;
    dialog.setAttribute('role', 'dialog');
    dialog.setAttribute('aria-modal', 'true');
    dialog.setAttribute('aria-labelledby', `${this.id}-title`);

    const header = document.createElement('div');
    header.className = 'litha-header';
    const titles = document.createElement('div');
    const title = document.createElement('p');
    title.id = `${this.id}-title`;
    title.className = 'litha-title';
    title.textContent = this.options.title;
    const subtitle = document.createElement('p');
    subtitle.className = 'litha-subtitle';
    subtitle.textContent = this.options.subtitle;
    titles.append(title, subtitle);
    const closeButton = document.createElement('button');
    closeButton.type = 'button';
    closeButton.className = 'litha-close';
    closeButton.setAttribute('aria-label', 'Fermer');
    closeButton.textContent = '×';
    closeButton.addEventListener('click', () => this.close());
    header.append(titles, closeButton);

    const art = document.createElement('div');
    art.className = 'litha-art';
    const template = document.createElement('template');
    template.innerHTML = machineSvg(this.id);
    art.append(template.content);

    const message = document.createElement('p');
    message.className = 'litha-message';
    message.dataset.part = 'message';
    message.setAttribute('aria-live', 'polite');

    const progressRow = document.createElement('div');
    progressRow.className = 'litha-progress-row';
    const bar = document.createElement('div');
    bar.className = 'litha-bar';
    bar.dataset.part = 'bar';
    bar.setAttribute('role', 'progressbar');
    bar.setAttribute('aria-valuemin', '0');
    bar.setAttribute('aria-valuemax', '100');
    bar.setAttribute('aria-label', 'Progression du chargement');
    const fill = document.createElement('div');
    fill.className = 'litha-bar-fill';
    fill.dataset.part = 'fill';
    bar.append(fill);
    const percent = document.createElement('span');
    percent.className = 'litha-percent';
    percent.dataset.part = 'percent';
    progressRow.append(bar, percent);

    const actions = document.createElement('div');
    actions.className = 'litha-actions';
    const action = document.createElement('button');
    action.type = 'button';
    action.className = 'litha-action';
    action.dataset.part = 'close-action';
    action.textContent = this.options.closeText;
    action.hidden = true;
    action.addEventListener('click', () => this.close());
    actions.append(action);

    dialog.append(header, art, message, progressRow, actions);
    root.append(dialog);
    (this.options.container || document.body).append(root);
    this.root = root;
  }

  render() {
    const drinkKey = this.options.drink;
    const drink = DRINKS[drinkKey];
    const running = this.state === 'determinate' || this.state === 'indeterminate';
    const ready = this.state === 'ready';
    const ratio = this.progress / 100;

    const glassPath = `M${drink.x1} ${drink.top} L${drink.x1 + 4} 344 Q180 354 ${drink.x2 - 4} 344 L${drink.x2} ${drink.top}`;
    this.part('glass').setAttribute('d', glassPath);
    this.part('rim').setAttribute('cy', drink.top);
    this.part('rim').setAttribute('rx', drink.rx);
    this.part('highlight').setAttribute('d', `M${drink.x1 + 8} ${drink.top + 10} L${drink.x1 + 11} 334`);
    const clip = this.part('clip');
    clip.setAttribute('x', drink.x1 + 1);
    clip.setAttribute('y', drink.top);
    clip.setAttribute('width', drink.x2 - drink.x1 - 2);
    clip.setAttribute('height', GLASS_BOTTOM - drink.top);

    const { coffee, milk, foam } = computeLevels(drinkKey, this.progress);
    const level = coffee + milk;
    this.part('coffee').setAttribute('y', GLASS_BOTTOM - coffee);
    this.part('coffee').setAttribute('height', coffee);
    this.part('milk').setAttribute('y', GLASS_BOTTOM - level);
    this.part('milk').setAttribute('height', milk);

    const surface = this.part('surface');
    surface.setAttribute('transform', `translate(0 ${GLASS_BOTTOM - level})`);
    surface.classList.toggle('litha-hidden', level <= 3);
    const top = this.part('top');
    top.setAttribute('rx', drink.rx - 2);
    top.setAttribute('fill', foam ? top.dataset.foam : top.dataset.crema);
    this.part('tiger').classList.toggle('litha-hidden', foam);
    this.part('heart').classList.toggle('litha-hidden', !(ready && drinkKey === 'cappuccino'));

    this.part('streams').classList.toggle('litha-hidden', !running);
    this.part('drops').classList.toggle('litha-hidden', !ready);
    this.part('vapor').classList.toggle('litha-hidden', !(ready || (running && ratio > 0.25)));
    this.part('wand').classList.toggle('litha-hidden', !(running && foam));
    this.part('led').setAttribute('fill', running ? '#4CD964' : '#F7C548');
    const angle = running ? -55 + Math.min(ratio * 5, 1) * 100 : -55;
    this.part('needle').style.transform = `rotate(${angle}deg)`;

    const indeterminate = this.state === 'indeterminate';
    const bar = this.part('bar');
    this.part('fill').style.width = `${indeterminate ? Math.max(this.progress, 8) : this.progress}%`;
    bar.classList.toggle('litha-bar-indeterminate', indeterminate);
    if (indeterminate) {
      bar.removeAttribute('aria-valuenow');
      bar.setAttribute('aria-valuetext', 'Chargement en cours');
    } else {
      bar.setAttribute('aria-valuenow', String(Math.round(this.progress)));
      bar.removeAttribute('aria-valuetext');
    }
    this.part('percent').textContent = indeterminate ? '…' : `${Math.round(this.progress)} %`;

    const action = this.part('close-action');
    action.hidden = !ready;
    if (ready) this.part('message').textContent = this.options.readyText;
  }
}

export { DRINKS };
export default LithaLoader;
