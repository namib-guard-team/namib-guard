import { useCallback } from 'react'
import type { FormEvent } from 'react'
import ReadState from '../components/ReadState'
import { useRead } from '../hooks/useRead'
import { useAction } from '../hooks/useAction'
import { decide, detective, runDetective } from '../services/operationsApi'
import type { Anomaly } from '../types/operations'

const labels: Record<string, string> = { pending: 'À examiner', accepted: 'Validée', rejected: 'Rejetée', review: 'En révision' }
const decisions = { accept: 'Validée', reject: 'Rejetée', review: 'En révision' }

export default function DetectivePage({ token, supervisor }: { token: string; supervisor: boolean }) {
  const load = useCallback((signal: AbortSignal) => detective(token, signal), [token])
  const read = useRead(load)
  const action = useAction()
  const enabled = read.online && read.state === 'ready' && !action.pending
  function submit(event: FormEvent<HTMLFormElement>, anomaly: Anomaly) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const choice = (event.nativeEvent as SubmitEvent).submitter?.getAttribute('value')
    if (!enabled || (choice !== 'accept' && choice !== 'reject')) return
    void action.run(() => decide(token, anomaly.id, choice, String(form.get('reason') ?? '').trim()), read.refresh)
  }
  return <section className="cockpit-panel">
    <h1>Data Detective</h1>
    <p>Les analyses actuelles portent sur les relevés LifeBand de démonstration. Mesure invalide ou absente · danger non écarté.</p>
    <ReadState {...read} savedAt={read.snapshot?.savedAt} />
    <button className="neutral-button" disabled={!enabled} onClick={() => void action.run(() => runDetective(token), read.refresh)}>Analyser le jeu simulé</button>
    {!supervisor && <p>La validation et le rejet nécessitent l’accès superviseur.</p>}
    {action.error && <p role="alert">Action non confirmée. {action.error}</p>}
    {read.snapshot?.value.anomalies.length === 0 && <p>Aucune anomalie retournée par l’API.</p>}
    <ul className="operations-list">{read.snapshot?.value.anomalies.map(anomaly => <li key={anomaly.id}>
      <h2>{anomaly.metric} · {anomaly.record_ref}</h2>
      <p>{labels[anomaly.status] ?? anomaly.status} · {anomaly.explanation}</p>
      <dl className="comparison">
        <div><dt>Avant</dt><dd>{anomaly.original_value ?? 'Indisponible'}</dd></div>
        <div><dt>Proposition après correction</dt><dd>{anomaly.proposed_value ?? 'Indisponible'}</dd></div>
      </dl>
      {supervisor && (anomaly.status === 'pending' || anomaly.status === 'review') && <form onSubmit={event => submit(event, anomaly)}>
        <label>Motif de décision <input name="reason" required minLength={5} maxLength={500} /></label>
        <button className="neutral-button" value="accept" disabled={!enabled}>Valider</button>
        <button className="neutral-button" value="reject" disabled={!enabled}>Rejeter</button>
      </form>}
      <details>
        <summary>Traçabilité</summary>
        <ul>{read.snapshot?.value.decisions.filter(decision => decision.anomaly_id === anomaly.id).map(decision => <li key={decision.id}>
          {decisions[decision.decision]} · {decision.reason} · Agent {decision.decided_by} · {decision.decided_at ?? 'Heure indisponible'}
        </li>)}</ul>
      </details>
    </li>)}</ul>
  </section>
}
