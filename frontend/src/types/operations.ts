export type Mission = { id: number; name: string; region: string; day: number; total_days: number }
export type Task = { id: number; title: string; mandatory: boolean; completed: boolean }
export type Checklist = { key: string; label: string; tasks: Task[] }
export type Anomaly = {
  id: number; metric: string; record_ref: string; kind: string; status: string
  original_value: number | null; proposed_value: number | null; explanation: string; proposed_action: string
}
export type Decision = {
  id: number; anomaly_id: number; reason: string; decided_at: string | null
  decided_by: number; decision: 'accept' | 'reject' | 'review'
}
