export type LithaDrink = 'espresso' | 'long' | 'cappuccino';

export interface LithaColors {
  primary?: string;
  'body-light'?: string;
  'body-dark'?: string;
  'bg-top'?: string;
  'bg-bottom'?: string;
  surface?: string;
  text?: string;
  'text-muted'?: string;
  track?: string;
  overlay?: string;
}

export interface LithaLoaderOptions {
  drink?: LithaDrink;
  title?: string;
  subtitle?: string;
  readyText?: string;
  closeText?: string;
  messages?: string[];
  messageInterval?: number;
  tickInterval?: number;
  indeterminateDuration?: number;
  closeOnEscape?: boolean;
  closeOnReady?: boolean;
  colors?: LithaColors;
  container?: HTMLElement | null;
  onClose?: () => void;
  onReady?: () => void;
}

export type LithaState = 'idle' | 'determinate' | 'indeterminate' | 'ready' | 'closed';

export declare const DEFAULT_MESSAGES: string[];
export declare const DRINKS: Record<LithaDrink, { label: string }>;

export declare function clampProgress(value: unknown): number | null;
export declare function indeterminateProgress(elapsedMs: number, durationMs: number): number;
export declare function computeLevels(drink: LithaDrink, progress: number): { coffee: number; milk: number; foam: boolean };

export declare class LithaLoader {
  constructor(options?: LithaLoaderOptions);
  readonly state: LithaState;
  readonly progress: number;
  start(options?: { progress?: number }): this;
  setProgress(value: number): this;
  stop(): this;
  close(): this;
  setDrink(drink: LithaDrink): this;
  destroy(): void;
}

export default LithaLoader;
