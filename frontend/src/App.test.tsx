import { renderToStaticMarkup } from 'react-dom/server'
import { expect, test } from 'vitest'
import App from './App'

test('affiche le nom et le rôle de l’application', () => {
  const page = renderToStaticMarkup(<App />)

  expect(page).toMatch(/<h1[^>]*>NAMIB GUARD<\/h1>/)
  expect(page).toContain('Application d’assistance à l’explorateur du désert du Namib.')
})
