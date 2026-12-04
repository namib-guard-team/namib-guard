import { useRef, useState } from 'react'
import { runScenario, scenarios, type LabScenario } from '../services/lab'
import ErrorBoundary from '../components/ErrorBoundary'

function LoadingFailure(): never {
  throw new Error('Erreur de chargement injectée par le laboratoire.')
}

export default function ResilienceLab() {
  const [results, setResults] = useState<Partial<Record<LabScenario, { observed: string; elapsed: number }>>>({})
  const [running, setRunning] = useState(false)
  const [failure, setFailure] = useState<number | null>(null)
  const locked = useRef(false)
  async function run(scenario: LabScenario) {
    if (locked.current) return
    if (scenario === 'loading') {
      setFailure(performance.now())
      return
    }
    locked.current = true
    setRunning(true)
    try {
      const result = await runScenario(scenario)
      setResults(previous => ({ ...previous, [scenario]: result }))
    } finally {
      locked.current = false
      setRunning(false)
    }
  }
  return <section className="cockpit-panel">
    <h1>Resilience Lab</h1>
    <p>Environnement de démonstration isolé. Les scénarios utilisent des réponses locales et ne modifient aucune donnée de mission.</p>
    <ul className="operations-list">{scenarios.map(([key, label]) => <li key={key}>
      <button className="neutral-button" disabled={running} onClick={() => void run(key)}>{label}</button>
      {results[key] && <p role="status">{results[key].observed} Durée locale mesurée · {Math.round(results[key].elapsed)} ms.</p>}
    </li>)}</ul>
    {failure !== null && <>
      <ErrorBoundary onFailure={() => setResults(previous => ({
        ...previous, loading: { observed: 'Erreur de rendu isolée.', elapsed: performance.now() - failure },
      }))}><LoadingFailure /></ErrorBoundary>
      <button className="neutral-button" onClick={() => {
        setFailure(null)
      }}>Fermer le scénario d’erreur</button>
    </>}
  </section>
}
