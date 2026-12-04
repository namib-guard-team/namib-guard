export type Measure = number | null
export type MeasureState = 'normal' | 'invalid' | 'unavailable'
export type HealthKey = 'heart_rate' | 'body_temperature' | 'activity'

export type Position = { latitude: number; longitude: number; simulated?: boolean }
export type Alert = {
  id: number
  title: string
  description: string
  severity: string
  source: string
  simulated: boolean
  created_at: string
}

export type Dashboard = {
  explorer_id: number
  mission: { id: number; name: string; region: string; day: number; total_days: number }
  updated_at: string
  simulated: boolean
  scenario_label: string
  health: Partial<Record<HealthKey, Measure>> & {
    states?: Partial<Record<HealthKey, MeasureState>>
    simulated?: boolean
  }
  environment: { air_temperature?: Measure; humidity?: Measure; wind_speed?: Measure; simulated?: boolean }
  position: Position | null
  devices: Partial<Record<'lifeband' | 'qrx16' | 'ch2019', {
    status: string
    battery_percent?: Measure
    snake_detected?: boolean
    simulated?: boolean
  }>>
  alerts: Alert[]
}

export type Resources = {
  simulated: boolean
  updated_at: string
  items: { kind: string; label: string; percent: Measure; status: string }[]
}

export type Weather = {
  real: { temperature: Measure; observed_at?: string } | null
  real_status: string
}

export type Trend = { date: string; values: Record<HealthKey, Measure> }
