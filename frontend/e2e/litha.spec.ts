import { expect, test } from '@playwright/test'

test('Litha accompagne une lecture lente puis disparaît à la réception des données', async ({ page }) => {
  let release!: () => void
  const pending = new Promise<void>(resolve => { release = resolve })
  await page.route('**/api/v1/anomalies', async route => {
    await pending
    await route.fulfill({ json: { anomalies: [] } })
  })
  await page.route('**/api/v1/validation-decisions', route => route.fulfill({ json: { decisions: [] } }))
  await page.goto('/detective')
  try {
    await expect(page.getByRole('dialog')).toBeVisible()
  } finally {
    release()
  }
  await expect(page.getByText('Aucune anomalie retournée par l’API.')).toBeVisible()
  await expect(page.getByRole('dialog')).toHaveCount(0)
})
