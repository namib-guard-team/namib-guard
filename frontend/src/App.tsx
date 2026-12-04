import { useState } from 'react'
import type { FormEvent } from 'react'
import { BrowserRouter, Link, NavLink, Navigate, Route, Routes, useLocation } from 'react-router'
import CockpitPage from './pages/CockpitPage'
import DetectivePage from './pages/DetectivePage'
import MissionsPage from './pages/MissionsPage'
import SupervisionPage from './pages/SupervisionPage'
import ResilienceLab from './pages/ResilienceLab'
import ErrorBoundary from './components/ErrorBoundary'
import { demoToken, supervisorDemoToken } from './services/api'

function Workspace() {
  const [explorer, setExplorer] = useState(demoToken)
  const [supervisor, setSupervisor] = useState('')
  const location = useLocation()
  function setToken(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const token = String(form.get('token') ?? '').trim()
    if (!token) return
    if (form.get('role') === 'supervisor') setSupervisor(token)
    else setExplorer(token)
    event.currentTarget.reset()
  }

  return <>
    <header className="workspace-nav">
      <Link to="/" className="workspace-brand">NAMIB GUARD</Link>
      <nav aria-label="Espaces NAMIB GUARD">
        <NavLink to="/" end>Cockpit</NavLink>
        <NavLink to="/detective">Data Detective</NavLink>
        <NavLink to="/missions">Missions</NavLink>
        <NavLink to="/qg">Supervision QG</NavLink>
        <NavLink to="/resilience">Resilience Lab</NavLink>
      </nav>
      <details>
        <summary>Accès API</summary>
        <form onSubmit={setToken}>
          <label>Rôle <select name="role"><option value="explorer">Explorateur</option><option value="supervisor">Superviseur</option></select></label>
          <label>Jeton <input type="password" name="token" autoComplete="off" required /></label>
          <button type="submit" className="neutral-button">Activer le jeton</button>
        </form>
        {supervisor && <button className="neutral-button" onClick={() => setSupervisor('')}>Fermer l’accès superviseur</button>}
      </details>
    </header>
    <ErrorBoundary key={location.pathname}>
      <Routes>
        <Route path="/" element={<CockpitPage key={explorer} token={explorer} />} />
        <Route path="/missions/:missionId?" element={<main className="workspace-content"><MissionsPage key={explorer} token={explorer} /></main>} />
        <Route path="/detective" element={<main className="workspace-content"><DetectivePage key={supervisor || explorer} token={supervisor || explorer} supervisor={Boolean(supervisor)} /></main>} />
        <Route path="/qg" element={<main className="workspace-content">
          {supervisor ? <SupervisionPage key={supervisor} token={supervisor} /> : <section className="cockpit-panel">
            <h1>Supervision QG</h1>
            <p>Saisissez un jeton superviseur dans Accès API ou ouvrez le QG de démonstration.</p>
            <button className="neutral-button" onClick={() => setSupervisor(supervisorDemoToken)}>Ouvrir le QG de démonstration</button>
          </section>}
        </main>} />
        <Route path="/resilience" element={<main className="workspace-content"><ResilienceLab /></main>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </ErrorBoundary>
  </>
}

export default function App() {
  return <BrowserRouter><Workspace /></BrowserRouter>
}
