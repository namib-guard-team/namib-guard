import 'fake-indexeddb/auto'
import { afterEach, expect, test, vi } from 'vitest'
import { request, errorMessage } from '../src/services/api'
import { readCache, saveCache } from '../src/services/readCache'
import { reconnectingSocket } from '../src/services/reconnect'
import { runScenario } from '../src/services/lab'

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

test.each([[401, 'Authentification'], [403, 'autorisée'], [429, 'Trop de demandes'], [503, 'HTTP 503']])(
  'classe la réponse HTTP %s et ne réessaie pas', async (status, message) => {
    const transport = vi.fn(async () => new Response(null, { status }))
    await expect(request('/sos', 'jeton', { transport, method: 'POST' })).rejects.toThrow(message)
    expect(transport).toHaveBeenCalledTimes(1)
  },
)

test('classe l’expiration, respecte l’annulation de l’appelant et détecte un format invalide', async () => {
  const transport: typeof fetch = async (_, options) => new Promise((_, reject) => {
    options?.signal?.addEventListener('abort', () => reject(options.signal?.reason), { once: true })
  })
  const garde = setTimeout(() => {}, 50)
  try {
    await expect(request('/test', '', { transport, timeout: 1 })).rejects.toThrow('Délai')
  } finally { clearTimeout(garde) }
  const controller = new AbortController()
  const pending = request('/test', '', { transport, signal: controller.signal })
  controller.abort()
  await expect(pending).rejects.toMatchObject({ name: 'AbortError' })
  await expect(request('/test', '', { transport: async () => new Response('HTML') })).rejects.toThrow('illisible')
  expect(errorMessage(new Error('interne'))).toMatch(/confirmée/)
})

test('synchrone les délais et s’arrête après le plafond de reconnexion', () => {
  vi.useFakeTimers()
  const sockets: EventTarget[] = []
  const open = vi.fn(() => {
    const socket = Object.assign(new EventTarget(), { close: vi.fn() })
    sockets.push(socket)
    return socket as unknown as WebSocket
  })
  const unavailable = vi.fn()
  const control = reconnectingSocket({ open, message: vi.fn(), unavailable, delay: 10, limit: 2 })
  control.start()
  control.start()
  sockets[0].dispatchEvent(new Event('close'))
  vi.advanceTimersByTime(9)
  expect(open).toHaveBeenCalledTimes(1)
  vi.advanceTimersByTime(1)
  sockets[1].dispatchEvent(new Event('close'))
  vi.advanceTimersByTime(20)
  sockets[2].dispatchEvent(new Event('close'))
  vi.advanceTimersByTime(100)
  expect(open).toHaveBeenCalledTimes(3)
  expect(unavailable).toHaveBeenCalledTimes(3)
  control.stop()
})

test('conserve séparément les données datées et tolère le stockage bloqué', async () => {
  await saveCache('test-copie', ['préparer'], 123)
  expect(await readCache('test-copie')).toEqual({ value: ['préparer'], savedAt: 123 })
  expect(await readCache('test-autre')).toBeUndefined()
  vi.stubGlobal('indexedDB', undefined)
  await expect(saveCache('test-copie', [])).resolves.toBeUndefined()
  await expect(readCache('test-copie')).resolves.toBeUndefined()
})

test.each([
  ['api', 'HTTP 503'], ['offline', 'Connexion'], ['invalid', 'Danger non écarté'],
  ['socket', '2 connexions observées'], ['recovery', 'Lecture rétablie'],
] as const)('mesure %s en isolation', async (scenario, text) => {
  const network = vi.fn()
  vi.stubGlobal('fetch', network)
  const result = await runScenario(scenario)
  expect(result.observed).toContain(text)
  expect(result.elapsed).toBeGreaterThanOrEqual(0)
  expect(network).not.toHaveBeenCalled()
})
