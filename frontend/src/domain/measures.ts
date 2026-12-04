import type { Dashboard, HealthKey, Trend } from '../types/cockpit'

export const metricLabels = {
  heart_rate: { label: 'Fréquence cardiaque', unit: 'bpm' },
  body_temperature: { label: 'Température corporelle', unit: '°C' },
  activity: { label: 'Activité', unit: '%' },
} satisfies Record<HealthKey, { label: string; unit: string }>

export const metrics: HealthKey[] = ['heart_rate', 'body_temperature', 'activity']

export function usableNumber(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value)
}

export function measureState(dashboard: Dashboard, key: HealthKey) {
  const state = dashboard.health.states?.[key]
  if (state === 'invalid' || state === 'unavailable') return state
  return state === 'normal' && usableNumber(dashboard.health[key]) ? 'normal' : 'unavailable'
}

export function addTrend(history: Trend[], dashboard: Dashboard): Trend[] {
  const previous = history.at(-1)
  // Une actualisation des alertes peut renvoyer le même relevé.
  if (previous?.date === dashboard.updated_at) return history
  function value(key: HealthKey) {
    return measureState(dashboard, key) === 'normal' ? dashboard.health[key] ?? null : null
  }
  return [...history.slice(-29), {
    date: dashboard.updated_at,
    values: { heart_rate: value('heart_rate'), body_temperature: value('body_temperature'), activity: value('activity') },
  }]
}

export function displayTime(date: string) {
  const time = new Date(date)
  return Number.isNaN(time.getTime()) ? 'heure inconnue' : time.toLocaleTimeString('fr-FR')
}

export function trackFreshness(previous: { date: string; receivedAt: number } | null, date: string, now: number) {
  // Le temps de mission peut être simulé. La fraîcheur dépend du temps écoulé côté client.
  const sample = previous?.date === date ? previous : { date, receivedAt: now }
  return { sample, stale: now - sample.receivedAt >= 20_000 }
}
