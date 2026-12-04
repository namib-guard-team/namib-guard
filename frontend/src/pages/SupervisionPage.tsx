import { useCallback, useEffect } from 'react'
import type { FormEvent } from 'react'
import ReadState from '../components/ReadState'
import { useAction } from '../hooks/useAction'
import { useRead } from '../hooks/useRead'
import { displayTime, measureState, metricLabels, metrics, usableNumber } from '../domain/measures'
import { supervision, updateAlert } from '../services/operationsApi'
import type { SupervisedAlert } from '../services/operationsApi'

const statuses = { active: 'Active', acknowledged: 'Acquittée', resolved: 'Résolue' }

export default function SupervisionPage({ token }: { token: string }) {
  const load = useCallback((signal: AbortSignal) => supervision(token, signal), [token])
  const read = useRead(load)
  const { refresh, online } = read
  const action = useAction()
  useEffect(() => {
    if (!online) return
    const id = window.setInterval(refresh, 15_000)
    return () => window.clearInterval(id)
  }, [online, refresh])
  const dashboard = read.snapshot?.value.dashboard
  const enabled = read.online && read.state === 'ready' && !action.pending
  function change(event: FormEvent<HTMLFormElement>, alert: SupervisedAlert) {
    event.preventDefault()
    if (!enabled) return
    const resolution = alert.status === 'acknowledged'
    const note = String(new FormData(event.currentTarget).get('note') ?? '').trim()
    void action.run(() => updateAlert(token, alert.id, resolution ? 'resolved' : 'acknowledged', note), read.refresh)
  }
  return <section className="cockpit-panel">
    <h1>Supervision QG</h1>
    <ReadState {...read} savedAt={read.snapshot?.savedAt} />
    {dashboard && <>
      <h2>{dashboard.mission.name} · Jour {dashboard.mission.day}</h2>
      <p>{dashboard.simulated ? 'Données de mission simulées · ' : ''}Dernier relevé {displayTime(dashboard.updated_at)}</p>
      <dl className="metric-grid">{metrics.map(key => <div className="metric" key={key}>
        <dt>{metricLabels[key].label}</dt>
        <dd>{measureState(dashboard, key) === 'normal'
          ? dashboard.health[key] + ' ' + metricLabels[key].unit : 'Indisponible ou invalide · Danger non écarté'}</dd>
      </div>)}</dl>
      {dashboard.position && usableNumber(dashboard.position.latitude) && usableNumber(dashboard.position.longitude) &&
        <p>Position {dashboard.simulated || dashboard.position.simulated ? 'simulée' : 'reçue'} · {dashboard.position.latitude.toFixed(4)}, {dashboard.position.longitude.toFixed(4)}</p>}
    </>}
    {action.error && <p role="alert">Modification non confirmée. {action.error}</p>}
    <h2>Alertes reçues</h2>
    {read.snapshot?.value.alerts.length === 0 && <p>Aucune alerte retournée par l’API.</p>}
    <ul className="alert-list">{read.snapshot?.value.alerts.map(alert => <li key={alert.id} data-critical={alert.severity === 'critical'}>
      <strong>{alert.title} · {statuses[alert.status]}</strong>
      <p>{alert.description} · {alert.source} · {displayTime(alert.created_at)}{alert.simulated ? ' · Simulé' : ''}</p>
      {alert.status !== 'resolved' && <form onSubmit={event => change(event, alert)}>
        {alert.status === 'acknowledged' && <label>Justification de résolution <input name="note" minLength={5} maxLength={500} required /></label>}
        <button className="neutral-button" disabled={!enabled}>{alert.status === 'active' ? 'Acquitter' : 'Résoudre'}</button>
      </form>}
    </li>)}</ul>
  </section>
}
