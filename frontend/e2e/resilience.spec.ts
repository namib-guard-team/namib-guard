import { expect, test } from '@playwright/test'

test('le laboratoire observe les six scénarios sans appel aux services de mission', async ({ page }) => {
  await page.route('**/api/**', route => route.abort())
  let apiCalls = 0
  page.on('request', request => { if (new URL(request.url()).pathname.startsWith('/api/')) apiCalls++ })
  await page.goto('/resilience')
  const scenarios = [
    ['Panne API', 'HTTP 503'], ['Perte de connexion', 'Connexion à l’API indisponible'],
    ['Mesure invalide', 'Danger non écarté'], ['Déconnexion WebSocket', '2 connexions observées'],
    ['Récupération après incident', 'Lecture rétablie'],
  ]
  for (const [button, result] of scenarios) {
    const item = page.getByRole('listitem').filter({ has: page.getByRole('button', { name: button }) })
    await item.getByRole('button').click()
    await expect(item.getByRole('status')).toContainText(result)
    await expect(item.getByRole('status')).toContainText('Durée locale mesurée')
  }
  await page.getByRole('button', { name: 'Erreur de chargement' }).click()
  await expect(page.getByRole('alert')).toContainText('Cette vue n’a pas pu être chargée.')
  await page.getByRole('button', { name: 'Fermer le scénario d’erreur' }).click()
  await expect(page.getByRole('alert')).toHaveCount(0)
  expect(apiCalls).toBe(0)
})

test('la copie des check-lists est disponible après rechargement hors connexion', async ({ context, page }) => {
  await page.route('**/api/v1/missions', route => route.fulfill({ json: { missions: [
    { id: 8, name: 'Mission Namib', region: 'Namib', day: 1, total_days: 4 },
  ] } }))
  await page.route('**/api/v1/missions/8/checklists', route => route.fulfill({ json: { checklists: [
    { key: 'exit', label: 'Sortie', tasks: [{ id: 1, title: 'Vérifier l’eau', completed: false, mandatory: true }] },
  ] } }))
  await page.goto('/missions')
  await page.getByRole('link', { name: /Mission Namib/ }).click()
  await expect(page.getByRole('checkbox', { name: /Vérifier l’eau/ })).toBeEnabled()
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready
    if (!navigator.serviceWorker.controller) await new Promise<void>(resolve => {
      navigator.serviceWorker.addEventListener('controllerchange', () => resolve(), { once: true })
    })
  })
  await context.setOffline(true)
  await expect(page.getByRole('checkbox', { name: /Vérifier l’eau/ })).toBeDisabled()
  await page.reload()
  await expect(page.getByRole('checkbox', { name: /Vérifier l’eau/ })).toBeDisabled()
  await expect(page.getByText('Copie non actualisée. Danger non écarté.').first()).toBeVisible()
})

test('le SOS reste non confirmé après un échec et aucune relance automatique ne part', async ({ page }) => {
  let attempts = 0
  await page.route('**/api/v1/dashboard', route => route.fulfill({ json: {
    explorer_id: 1, mission: { id: 8, name: 'Mission Namib', region: 'Namib', day: 1, total_days: 4 },
    updated_at: '2026-12-04T08:30:00Z', simulated: true, scenario_label: 'Démonstration',
    health: { heart_rate: 82, states: { heart_rate: 'normal' } },
    environment: {}, position: null, devices: {}, alerts: [],
  } }))
  await page.route('**/api/v1/resources', route => route.fulfill({ json: { simulated: true, items: [] } }))
  await page.route('**/api/v1/weather', route => route.fulfill({ json: { real_status: 'unavailable', real: null } }))
  await page.route('**/api/v1/sos', route => {
    attempts++
    return route.fulfill({ status: 503 })
  })
  await page.goto('/')
  const sos = page.getByRole('button', { name: 'SOS', exact: true })
  await expect(sos).toBeEnabled()
  await sos.press('Enter')
  const cancel = page.getByRole('button', { name: 'Annuler' })
  await expect(cancel).toBeFocused()
  await cancel.press('Enter')
  await expect(sos).toBeFocused()
  expect(attempts).toBe(0)
  await sos.click()
  await page.getByRole('button', { name: 'Confirmer le SOS' }).dblclick()
  await expect(page.getByText('Envoi du SOS non confirmé.')).toBeVisible()
  expect(attempts).toBe(1)
})
