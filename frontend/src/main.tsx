import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './index.css'

const root = document.getElementById('root')

if (!root) {
  throw new Error('Le point de montage de NAMIB GUARD est introuvable.')
}

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
