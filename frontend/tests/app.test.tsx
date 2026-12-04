import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeAll, beforeEach, expect, test, vi } from 'vitest'
import App from '../src/App'
import type { Dashboard } from '../src/types/cockpit'

// Le transport WebSocket est piloté par le test, sans ouverture réseau.
class TestSocket extends EventTarget {
  static CLOSED = 3
  static instances: TestSocket[] = []
  readyState = 1
  constructor(readonly url: URL) {
    super()
    TestSocket.instances.push(this)
  }
  close() {
    this.readyState = TestSocket.CLOSED
    this.dispatchEvent(new Event('close'))
  }
}

vi.mock('leaflet', () => {
  const marker = { setLatLng: () => marker, addTo: () => marker }
  const layer = { on: () => layer, addTo: () => layer }
  return {
    map: () => ({ getZoom: () => 0, setView: vi.fn(), remove: vi.fn() }),
    circleMarker: () => marker,
    tileLayer: () => layer,
  }
})

// Charger le module Recharts une fois permet de tester les relevés sans mesurer la durée de compilation de Vite.
beforeAll(async () => {
  await import('../src/components/HealthTrend')
}, 60_000)

const fixture: Dashboard = {
  explorer_id: 1,
  mission: { id: 2, name: 'Expédition Namib', region: 'Namib', day: 2, total_days: 4 },
  simulated: true, scenario_label: 'Situation normale', updated_at: '2026-12-04T08:30:00Z',
  health: { heart_rate: 82, body_temperature: 99, activity: null, states: {
    heart_rate: 'normal', body_temperature: 'invalid', activity: 'normal',
  } },
  environment: { air_temperature: 35 },
  position: { latitude: -24.73, longitude: 15.34 },
  devices: { lifeband: { status: 'online' }, qrx16: { status: 'following', battery_percent: 67 },
    ch2019: { status: 'monitoring', snake_detected: true } },
  alerts: [{ id: 1, title: 'Périmètre', severity: 'critical', description: 'Détection au camp',
    source: 'CH2019', simulated: true, created_at: '2026-12-04T08:30:00Z' }],
}

let dashboard: Dashboard
let fail = false
let failSos = false
const fetchMock = vi.fn(async (url: URL) => {
  switch (url.pathname) {
    case '/api/v1/dashboard': return fail ? new Response('', { status: 503 }) : Response.json(dashboard)
    case '/api/v1/resources': return Response.json({
      simulated: true, items: [{ kind: 'water', label: 'Eau', percent: 10, status: 'critical' }],
    })
    case '/api/v1/weather': return Response.json({ real_status: 'available', real: { temperature: 29, observed_at: '08:30' } })
    case '/api/v1/sos': return failSos ? Response.json({}) : Response.json({ alert_id: 7 }, { status: 201 })
    case '/api/v1/simulation/scenario': return Response.json({ simulated: true })
    default: throw new Error('Route imprévue')
  }
})

beforeEach(() => {
  dashboard = structuredClone(fixture)
  fail = false
  failSos = false
  fetchMock.mockClear()
  TestSocket.instances = []
  vi.stubGlobal('fetch', fetchMock)
  vi.stubGlobal('WebSocket', TestSocket)
})

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

test('affiche le chargement, la mission, les mesures validées et la navigation', { timeout: 15_000 }, async () => {
  render(<App />)
  expect(screen.getByText('Chargement des données de mission…')).toBeTruthy()
  const navigation = screen.getByRole('navigation', { name: 'Navigation du cockpit' })
  expect(within(navigation).getByRole('link', { name: 'Carte' }).getAttribute('href')).toBe('#carte')
  expect(await screen.findByRole('heading', { name: 'Expédition Namib' })).toBeTruthy()
  expect(screen.getByText('82 bpm')).toBeTruthy()
  expect(screen.getByText('Mesure invalide')).toBeTruthy()
  expect(screen.queryByText('99 °C')).toBeNull()
  expect(screen.getByText('Indisponible', { exact: true })).toBeTruthy()
  expect(screen.getByText('Niveau critique')).toBeTruthy()
  expect(screen.getByText('Données de mission simulées')).toBeTruthy()
  expect(screen.getByText('Critique · Périmètre')).toBeTruthy()
  expect(await screen.findByText('Open-Meteo · 29 °C')).toBeTruthy()
  expect(await screen.findByRole('region', { name: 'Carte interactive de l’explorateur' }, { timeout: 10_000 })).toBeTruthy()
})

test('relance l’API après une erreur et actualise les mesures sur un événement du suivi', { timeout: 15_000 }, async () => {
  fail = true
  render(<App />)
  expect(await screen.findByText(/Danger non écarté/)).toBeTruthy()
  expect(screen.getByText('Position indisponible.')).toBeTruthy()
  fail = false
  fireEvent.click(screen.getByRole('button', { name: 'Réessayer l’API' }))
  expect(await screen.findByText('82 bpm')).toBeTruthy()
  dashboard.health.heart_rate = 95
  dashboard.updated_at = '2026-12-04T08:30:02Z'
  act(() => TestSocket.instances[0].dispatchEvent(new Event('message')))
  expect(await screen.findByText('95 bpm')).toBeTruthy()
  expect(screen.getByText('Suivi en direct')).toBeTruthy()
  expect(await screen.findByText('Historique LifeBand · bpm', {}, { timeout: 10_000 })).toBeTruthy()
  fireEvent.change(screen.getByRole('combobox', { name: 'Mesure du graphique' }), { target: { value: 'body_temperature' } })
  expect(screen.getByText('Historique LifeBand · °C')).toBeTruthy()
  expect(screen.queryByText(/· 99 °C/)).toBeNull()
})

test('conserve le dernier relevé et désactive le SOS lors d’une coupure', async () => {
  render(<App />)
  await screen.findByText('82 bpm')
  vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false)
  act(() => window.dispatchEvent(new Event('offline')))
  expect(screen.getByText('Hors connexion')).toBeTruthy()
  expect(screen.getByText('82 bpm')).toBeTruthy()
  expect(screen.getByText(/Données non actualisées/)).toBeTruthy()
  expect(screen.getByRole<HTMLButtonElement>('button', { name: 'SOS' }).disabled).toBe(true)
})

test('annule une demande SOS puis confirme uniquement après la réponse serveur', async () => {
  render(<App />)
  await screen.findByText('82 bpm')
  const sos = screen.getByRole('button', { name: 'SOS' })
  expect(document.activeElement).not.toBe(sos)
  fireEvent.click(sos)
  const cancel = screen.getByRole('button', { name: 'Annuler' })
  expect(document.activeElement).toBe(cancel)
  fireEvent.click(cancel)
  expect(document.activeElement).toBe(sos)
  expect(fetchMock.mock.calls.some(([url]) => url.pathname.endsWith('/sos'))).toBe(false)
  fireEvent.click(sos)
  fireEvent.click(screen.getByRole('button', { name: 'Confirmer le SOS' }))
  expect(await screen.findByText('SOS enregistré par le QG de démonstration.')).toBeTruthy()
})

test('signale un SOS sans identifiant de confirmation et envoie un scénario simulé distinct', async () => {
  failSos = true
  render(<App />)
  await screen.findByText('82 bpm')
  fireEvent.click(screen.getByRole('button', { name: 'SOS' }))
  fireEvent.click(screen.getByRole('button', { name: 'Confirmer le SOS' }))
  expect(await screen.findByText('Envoi du SOS non confirmé.')).toBeTruthy()
  await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Simuler un dépassement' })))
  expect(fetchMock.mock.calls.some(([url]) => url.pathname.endsWith('/simulation/scenario'))).toBe(true)
})
