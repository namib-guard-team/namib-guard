import type { Dashboard, Resources, Weather } from '../types/cockpit'

// Jeton public du serveur en mode démonstration. Un autre jeton reste en mémoire.
export const demoToken = 'explorer-demo-token'
const baseUrl = import.meta.env.VITE_API_URL || window.location.origin

async function request<T>(path: string, token: string, signal?: AbortSignal, payload?: object): Promise<T> {
  const response = await fetch(new URL('/api/v1' + path, baseUrl), {
    method: payload ? 'POST' : 'GET',
    signal,
    headers: {
      Authorization: 'Bearer ' + token,
      ...(payload ? { 'Content-Type': 'application/json' } : {}),
    },
    body: payload ? JSON.stringify(payload) : undefined,
  })
  if (!response.ok) throw new Error('API indisponible (HTTP ' + response.status + ').')
  return response.json() as Promise<T>
}

export function loadDashboard(token: string, signal: AbortSignal) {
  return request<Dashboard>('/dashboard', token, signal)
}

export function loadResources(token: string, signal: AbortSignal) {
  return request<Resources>('/resources', token, signal)
}

export function loadWeather(token: string, signal: AbortSignal) {
  return request<Weather>('/weather', token, signal)
}

export async function sendSos(token: string, dashboard: Dashboard) {
  const response = await request<{ alert_id?: number }>('/sos', token, AbortSignal.timeout(10_000), {
    explorer_id: dashboard.explorer_id,
    mission_id: dashboard.mission.id,
    message: 'Assistance urgente nécessaire',
  })
  if (!Number.isInteger(response.alert_id)) throw new Error('Confirmation SOS manquante.')
}

export function simulateHeat(token: string) {
  return request('/simulation/scenario', token, AbortSignal.timeout(10_000), { scenario: 'heatstroke' })
}

export function watchChannel(channel: 'monitoring' | 'alerts', token: string) {
  const url = new URL('/ws/' + channel, baseUrl)
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  url.searchParams.set('token', token)
  return new WebSocket(url)
}
