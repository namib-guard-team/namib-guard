import { act, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import pageHtml from '../index.html?raw'

beforeEach(() => {
  // Chaque scénario doit réexécuter le point d’entrée avec son propre document.
  vi.resetModules()
  vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 503 })))
  class SocketLocal extends EventTarget {
    close() {}
  }
  vi.stubGlobal('WebSocket', SocketLocal)
})

afterEach(() => {
  document.body.replaceChildren()
  vi.unstubAllGlobals()
})

// Le premier import transforme aussi les composants et la feuille Tailwind.
test('monte l’application dans le document servi par Vite', { timeout: 15_000 }, async () => {
  const page = new DOMParser().parseFromString(pageHtml, 'text/html')
  document.body.replaceChildren(...page.body.children)

  await act(async () => {
    await import('../src/main')
  })

  expect(screen.getByRole('main').closest('#root')).toBeTruthy()
})

test('signale un document dépourvu de point de montage', async () => {
  await expect(import('../src/main')).rejects.toThrow(
    'Le point de montage de NAMIB GUARD est introuvable.',
  )
})
