import { useCallback, type FormEvent } from 'react'
import { Link, useParams } from 'react-router'
import ReadState from '../components/ReadState'
import { useRead } from '../hooks/useRead'
import { useAction } from '../hooks/useAction'
import { demoToken } from '../services/api'
import { checklists, createTask, missions, updateTask } from '../services/operationsApi'

export default function MissionsPage({ token }: { token: string }) {
  const load = useCallback((signal: AbortSignal) => missions(token, signal), [token])
  const read = useRead(load, token === demoToken ? 'missions' : undefined)
  const { missionId } = useParams()
  return <section className="cockpit-panel">
    <h1>Missions et check-lists</h1>
    <ReadState {...read} savedAt={read.snapshot?.savedAt} />
    <ul className="operations-list">{read.snapshot?.value.map(mission => <li key={mission.id}>
      <Link to={'/missions/' + mission.id}>{mission.name}</Link> · {mission.region} · Jour {mission.day}/{mission.total_days}
    </li>)}</ul>
    {missionId && <MissionTasks key={missionId} id={Number(missionId)} token={token} />}
  </section>
}

function MissionTasks({ id, token }: { id: number; token: string }) {
  const load = useCallback((signal: AbortSignal) => checklists(token, id, signal), [id, token])
  const read = useRead(load, token === demoToken ? 'checklists-' + id : undefined)
  const action = useAction()
  const enabled = read.online && read.state === 'ready' && !action.pending
  function add(event: FormEvent<HTMLFormElement>, checklist: string) {
    event.preventDefault()
    const form = event.currentTarget
    const title = String(new FormData(form).get('title') ?? '').trim()
    if (!enabled || title.length < 3) return
    void action.run(() => createTask(token, id, checklist, title), () => {
      form.reset()
      read.refresh()
    })
  }
  return <section>
    <h2>Préparation et suivi</h2>
    <ReadState {...read} savedAt={read.snapshot?.savedAt} />
    {action.error && <p role="alert">Modification non confirmée. {action.error}</p>}
    {read.snapshot?.value.map(list => <fieldset key={list.key}>
      <legend>{list.label}</legend>
      <ul className="operations-list">{list.tasks.map(task => <li key={task.id}>
        <label><input type="checkbox" checked={task.completed} disabled={!enabled}
          onChange={() => void action.run(() => updateTask(token, task), read.refresh)} />
          {' '}{task.title}{task.mandatory ? ' · Obligatoire' : ''}
        </label>
      </li>)}</ul>
      <form onSubmit={event => add(event, list.key)}>
        <label>Tâche à ajouter <input name="title" minLength={3} maxLength={200} required /></label>
        <button className="neutral-button" disabled={!enabled}>Ajouter à la check-list</button>
      </form>
    </fieldset>)}
  </section>
}
