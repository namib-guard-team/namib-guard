import type { Anomaly, Checklist, Decision, Mission, Task } from '../types/operations'
import type { Alert, Dashboard } from '../types/cockpit'
import { request } from './api'

export async function missions(token: string, signal: AbortSignal) {
  return (await request<{ missions: Mission[] }>('/missions', token, { signal })).missions
}

export async function checklists(token: string, id: number, signal: AbortSignal) {
  return (await request<{ checklists: Checklist[] }>('/missions/' + id + '/checklists', token, { signal })).checklists
}

export function createTask(token: string, mission: number, checklist: string, title: string) {
  return request<Task>('/tasks', token, { method: 'POST', payload: { mission_id: mission, title, checklist } })
}

export function updateTask(token: string, task: Task) {
  return request<Task>('/tasks/' + task.id, token, { method: 'PATCH', payload: { completed: !task.completed } })
}

export async function detective(token: string, signal: AbortSignal) {
  const [anomalies, decisions] = await Promise.all([
    request<{ anomalies: Anomaly[] }>('/anomalies', token, { signal }),
    request<{ decisions: Decision[] }>('/validation-decisions', token, { signal }),
  ])
  return { anomalies: anomalies.anomalies, decisions: decisions.decisions }
}

export function runDetective(token: string) {
  return request('/data-detective/run', token, { method: 'POST' })
}

export function decide(token: string, anomalyId: number, decision: 'accept' | 'reject', reason: string) {
  return request<Decision>('/validation-decisions', token, {
    method: 'POST', payload: { anomaly_id: anomalyId, decision, reason },
  })
}

export type SupervisedAlert = Alert & { status: 'active' | 'acknowledged' | 'resolved' }

export async function supervision(token: string, signal: AbortSignal) {
  const dashboard = await request<Dashboard>('/dashboard', token, { signal })
  const { alerts } = await request<{ alerts: SupervisedAlert[] }>(
    '/alerts?mission_id=' + dashboard.mission.id, token, { signal },
  )
  return { dashboard, alerts }
}

export function updateAlert(token: string, id: number, status: 'acknowledged' | 'resolved', note: string) {
  return request<{ alert: SupervisedAlert }>('/alerts/' + id, token, {
    method: 'PATCH', payload: { status, note },
  })
}
