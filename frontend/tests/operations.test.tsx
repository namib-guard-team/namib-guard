import 'fake-indexeddb/auto'
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../src/App'
import { saveCache } from '../src/services/readCache'

vi.setConfig({ testTimeout: 20_000 })

const mission = { id: 8, name: 'Mission Namib', region: 'Namib', day: 2, total_days: 5 }
let completed = false
let newTask = ''
let decisions: { id: number; anomaly_id: number; decision: string; reason: string; decided_by: number }[] = []
let alertStatus = 'active'
let failing = false
let rejectDecision = false

const transport = vi.fn(async (url: URL, init?: RequestInit) => {
  const body = init?.body ? JSON.parse(String(init.body)) : undefined
  switch (url.pathname) {
    case '/api/v1/missions': return failing ? new Response(null, { status: 503 }) : Response.json({ missions: [mission] })
    case '/api/v1/missions/8/checklists': return Response.json({ checklists: [
      { key: 'exit', label: 'Sortie', tasks: [
        { id: 5, title: 'Vérifier l’eau', mandatory: true, completed },
        ...(newTask ? [{ id: 6, title: newTask, completed: false }] : []),
      ] },
    ] })
    case '/api/v1/tasks': newTask = body.title; return Response.json({ id: 6, title: newTask })
    case '/api/v1/tasks/5': completed = body.completed; return Response.json({ id: 5, completed })
    case '/api/v1/anomalies': return Response.json({ anomalies: [4, 5].map(id => ({
      id, metric: 'Pouls', record_ref: 'Relevé ' + id, kind: 'range', status: decisions.some(d => d.anomaly_id === id) ? 'accepted' : 'pending',
      original_value: 999, proposed_value: 82, explanation: 'Valeur hors plage',
    })) })
    case '/api/v1/validation-decisions':
      if (init?.method === 'POST' && rejectDecision) return new Response(null, { status: 403 })
      if (init?.method === 'POST') decisions.push({ id: decisions.length + 1, decided_by: 2, ...body })
      return Response.json(init?.method === 'POST' ? decisions.at(-1) : { decisions })
    case '/api/v1/data-detective/run': return Response.json({ run_id: 'demo' })
    case '/api/v1/dashboard': return Response.json({
      mission, updated_at: '2026-12-04T08:30:00Z', simulated: true,
      health: { heart_rate: 82, states: { heart_rate: 'normal' } },
      position: { latitude: -24.73, longitude: 15.34 },
    })
    case '/api/v1/alerts': return Response.json({ alerts: [{
      id: 3, title: 'Périmètre', severity: 'critical', description: 'Détection au camp', status: alertStatus,
      source: 'CH2019', simulated: true, created_at: '2026-12-04T08:30:00Z',
    }] })
    case '/api/v1/alerts/3': alertStatus = body.status; return Response.json({ alert: { id: 3, status: alertStatus } })
    default: throw new Error('Route imprévue')
  }
})

beforeEach(() => {
  completed = false
  newTask = ''
  alertStatus = 'active'
  failing = false
  rejectDecision = false
  decisions = []
  transport.mockClear()
  vi.stubGlobal('fetch', transport)
})
afterEach(() => {
  cleanup()
  history.replaceState(null, '', '/')
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

function at(path: string) {
  history.replaceState(null, '', path)
  render(<App />)
}

test('sélectionne une mission, enregistre une tâche, puis passe en lecture seule hors connexion', async () => {
  at('/missions')
  fireEvent.click(await screen.findByRole('link', { name: /Mission Namib/ }))
  const task = await screen.findByRole<HTMLInputElement>('checkbox', { name: /Vérifier l’eau/ })
  fireEvent.change(screen.getByLabelText('Tâche à ajouter'), { target: { value: 'Ranger la gourde' } })
  fireEvent.click(screen.getByRole('button', { name: 'Ajouter à la check-list' }))
  await screen.findByRole('checkbox', { name: 'Ranger la gourde' })
  fireEvent.click(task)
  await screen.findByRole('checkbox', { name: /Vérifier l’eau/, checked: true })
  vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false)
  act(() => window.dispatchEvent(new Event('offline')))
  expect(task.disabled).toBe(true)
  expect(screen.getAllByText(/consultation uniquement/)).not.toHaveLength(0)
})

test('affiche l’échec de lecture et permet une nouvelle lecture explicite', async () => {
  failing = true
  at('/missions')
  const retry = await screen.findByRole('button', { name: 'Réessayer la lecture' })
  failing = false
  fireEvent.click(retry)
  expect(await screen.findByRole('link', { name: /Mission Namib/ })).toBeTruthy()
})

test('compare les valeurs et trace une validation et un rejet via le rôle superviseur', async () => {
  at('/qg')
  fireEvent.click(screen.getByRole('button', { name: 'Ouvrir le QG de démonstration' }))
  fireEvent.click(screen.getByRole('link', { name: 'Data Detective' }))
  expect(await screen.findAllByText('999')).toHaveLength(2)
  expect(screen.getAllByText('82')).toHaveLength(2)
  for (const [id, label] of [[4, 'Valider'], [5, 'Rejeter']] as const) {
    const item = (await screen.findByRole('heading', { name: 'Pouls · Relevé ' + id })).closest('li')!
    fireEvent.change(within(item).getByLabelText('Motif de décision'), { target: { value: 'Motif de test ' + id } })
    fireEvent.click(within(item).getByRole('button', { name: label }))
    expect(await within(item).findByText(new RegExp('Motif de test ' + id))).toBeTruthy()
  }
  expect(decisions.map(d => d.decision)).toEqual(['accept', 'reject'])
})

test('acquitte puis résout une alerte QG avec justification', async () => {
  at('/qg')
  fireEvent.click(screen.getByRole('button', { name: 'Ouvrir le QG de démonstration' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Acquitter' }))
  expect(screen.getByText('Position simulée · -24.7300, 15.3400')).toBeTruthy()
  const justification = await screen.findByLabelText('Justification de résolution')
  fireEvent.change(justification, { target: { value: 'Périmètre vérifié' } })
  fireEvent.click(screen.getByRole('button', { name: 'Résoudre' }))
  expect(await screen.findByText('Périmètre · Résolue')).toBeTruthy()
})

test('envoie le jeton du rôle choisi, puis retire l’accès superviseur', async () => {
  at('/missions')
  await screen.findByRole('link', { name: /Mission Namib/ })
  fireEvent.click(screen.getByText('Accès API'))
  const token = screen.getByLabelText('Jeton')
  const submit = screen.getByRole('button', { name: 'Activer le jeton' })
  fireEvent.change(token, { target: { value: '   ' } })
  fireEvent.click(submit)
  fireEvent.change(token, { target: { value: 'explorateur-personnel' } })
  fireEvent.click(submit)
  await screen.findByRole('link', { name: /Mission Namib/ })
  expect(transport.mock.calls.some(([, init]) => new Headers(init?.headers).get('Authorization') === 'Bearer explorateur-personnel')).toBe(true)
  fireEvent.change(screen.getByLabelText('Rôle'), { target: { value: 'supervisor' } })
  fireEvent.change(token, { target: { value: 'superviseur-personnel' } })
  fireEvent.click(submit)
  fireEvent.click(screen.getByRole('link', { name: 'Supervision QG' }))
  await screen.findByRole('button', { name: 'Acquitter' })
  expect(transport.mock.calls.some(([, init]) => new Headers(init?.headers).get('Authorization') === 'Bearer superviseur-personnel')).toBe(true)
  fireEvent.click(screen.getByRole('button', { name: 'Fermer l’accès superviseur' }))
  expect(screen.getByRole('button', { name: 'Ouvrir le QG de démonstration' })).toBeTruthy()
})

test('restaure la copie des missions lors d’un premier affichage hors connexion', async () => {
  await saveCache('missions', [mission], 123)
  vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false)
  at('/missions')
  expect(await screen.findByRole('link', { name: /Mission Namib/ })).toBeTruthy()
  expect(screen.getByText(/Copie non actualisée/)).toBeTruthy()
  expect(transport).not.toHaveBeenCalled()
})

test('analyse le jeu simulé et laisse la décision ouverte après un refus API', async () => {
  rejectDecision = true
  at('/qg')
  fireEvent.click(screen.getByRole('button', { name: 'Ouvrir le QG de démonstration' }))
  fireEvent.click(screen.getByRole('link', { name: 'Data Detective' }))
  const action = await screen.findByRole('button', { name: 'Analyser le jeu simulé' })
  await screen.findAllByText('999')
  fireEvent.click(action)
  const card = (await screen.findByRole('heading', { name: 'Pouls · Relevé 4' })).closest('li')!
  const input = within(card).getByLabelText('Motif de décision')
  fireEvent.change(input, { target: { value: 'Relire la mesure brute' } })
  fireEvent.click(within(card).getByRole('button', { name: 'Rejeter' }))
  expect(await screen.findByText(/Action non confirmée/)).toBeTruthy()
  expect(transport.mock.calls.filter(([url, init]) => url.pathname.endsWith('/validation-decisions') && init?.method === 'POST')).toHaveLength(1)
  expect(decisions).toEqual([])
})

test('isole une erreur de chargement dans le laboratoire puis permet de le refermer', async () => {
  const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {})
  at('/resilience')
  fireEvent.click(screen.getByRole('button', { name: 'Erreur de chargement' }))
  expect(await screen.findByText('Cette vue n’a pas pu être chargée.')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Fermer le scénario d’erreur' }))
  expect(screen.queryByText('Cette vue n’a pas pu être chargée.')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Panne API' }))
  expect(await screen.findByText(/HTTP 503.*Durée locale mesurée/)).toBeTruthy()
  expect(transport).not.toHaveBeenCalled()
  consoleError.mockRestore()
})
