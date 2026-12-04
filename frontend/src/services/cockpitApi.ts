import type { Dashboard, Resources, Weather } from '../types/cockpit'

import { baseUrl, request } from './api'

export function loadDashboard(token: string, signal: AbortSignal) {
  return request<Dashboard>('/dashboard', token, { signal })
}

export function loadResources(token: string, signal: AbortSignal) {
  return request<Resources>('/resources', token, { signal })
}

export function loadWeather(token: string, signal: AbortSignal) {
  return request<Weather>('/weather', token, { signal })
}

export async function sendSos(token: string, dashboard: Dashboard) {
  const response = await request<{ alert_id?: number }>('/sos', token, { method: 'POST', timeout: 10_000, payload: {
    explorer_id: dashboard.explorer_id,
    mission_id: dashboard.mission.id,
    message: 'Assistance urgente nécessaire',
  } })
  if (!Number.isInteger(response.alert_id)) throw new Error('Confirmation SOS manquante.')
}

export function simulateHeat(token: string) {
  return request('/simulation/scenario', token, { method: 'POST', timeout: 10_000, payload: { scenario: 'heatstroke' } })
}

export function watchChannel(channel: 'monitoring' | 'alerts', token: string) {
  const url = new URL('/ws/' + channel, baseUrl)
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  url.searchParams.set('token', token)
  return new WebSocket(url)
}
