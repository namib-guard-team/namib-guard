import { cleanup, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test } from 'vitest'
import App from '../src/App'

afterEach(cleanup)

test('présente le nom et le rôle de l’application dans la zone principale', () => {
  render(<App />)

  const accueil = within(screen.getByRole('main'))
  expect(accueil.getByRole('heading', { level: 1, name: 'NAMIB GUARD' }).textContent).toBe(
    'NAMIB GUARD',
  )
  expect(
    accueil.getByText('Application d’assistance à l’explorateur du désert du Namib.'),
  ).toBeTruthy()
})
