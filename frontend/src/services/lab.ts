import { request } from './api'
import { reconnectingSocket } from './reconnect'
import { measureState } from '../domain/measures'
import type { Dashboard } from '../types/cockpit'

export const scenarios = [
  ['api', 'Panne API'], ['offline', 'Perte de connexion'], ['invalid', 'Mesure invalide'],
  ['socket', 'Déconnexion WebSocket'], ['loading', 'Erreur de chargement'], ['recovery', 'Récupération après incident'],
] as const
export type LabScenario = typeof scenarios[number][0]

function fixtureSocket() {
  const events = new EventTarget()
  return Object.assign(events, { close: () => events.dispatchEvent(new Event('close')) })
}

export async function runScenario(scenario: Exclude<LabScenario, 'loading'>) {
  const start = performance.now()
  let observed = ''
  if (scenario === 'api' || scenario === 'recovery') {
    const transport: typeof fetch = async () => new Response(null, { status: 503 })
    try {
      await request('/dashboard', '', { transport })
    } catch (error) {
      observed = error instanceof Error ? error.message : 'Échec détecté.'
    }
    if (scenario === 'recovery') {
      const reading = await request<{ recovered: boolean }>('/dashboard', '', {
        transport: async () => Response.json({ recovered: true }),
      })
      if (reading.recovered) observed += ' Lecture rétablie après une nouvelle tentative.'
    }
  } else if (scenario === 'offline') {
    try {
      await request('/dashboard', '', { transport: async () => { throw new TypeError('Hors connexion simulée') } })
    } catch (error) {
      observed = error instanceof Error ? error.message : 'Perte de connexion détectée.'
    }
  } else if (scenario === 'invalid') {
    const dashboard = { health: { heart_rate: 999, states: { heart_rate: 'invalid' } } } as Dashboard
    observed = measureState(dashboard, 'heart_rate') === 'invalid' ? 'Mesure écartée. Danger non écarté.' : 'Mesure non filtrée.'
  } else {
    observed = await new Promise<string>(resolve => {
      let connections = 0
      const control = reconnectingSocket({
        delay: 20,
        limit: 1,
        open: () => {
          const socket = fixtureSocket()
          connections++
          queueMicrotask(() => socket.dispatchEvent(new Event(connections === 1 ? 'close' : 'message')))
          return socket as unknown as WebSocket
        },
        message: () => { control.stop(); resolve('Flux rétabli après ' + connections + ' connexions observées.') },
        unavailable: () => {},
      })
      control.start()
    })
  }
  return { observed, elapsed: performance.now() - start }
}
