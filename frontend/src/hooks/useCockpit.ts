import { useCallback, useEffect, useRef, useState } from 'react'
import { addTrend, trackFreshness } from '../domain/measures'
import { loadDashboard, loadResources, loadWeather, watchChannel } from '../services/cockpitApi'
import type { Dashboard, Resources, Trend, Weather } from '../types/cockpit'

type Snapshot = {
  dashboard: Dashboard | null
  resources: Resources | null
  history: Trend[]
  status: 'loading' | 'ready' | 'stale' | 'error'
}

export function useCockpit(token: string) {
  const [snapshot, setSnapshot] = useState<Snapshot>({
    dashboard: null, resources: null, history: [], status: 'loading',
  })
  const [weather, setWeather] = useState<Weather | null>(null)
  const [online, setOnline] = useState(navigator.onLine)
  const [live, setLive] = useState(false)
  const reload = useRef<() => void>(() => {})
  const retry = useCallback(() => reload.current(), [])

  useEffect(() => {
    const lifetime = new AbortController()
    let active = false
    let pending = false
    let sockets: WebSocket[] = []
    let weatherAt = -Infinity
    let lastSample: { date: string; receivedAt: number } | null = null

    async function refresh() {
      if (lifetime.signal.aborted || !navigator.onLine) return
      if (active) { pending = true; return }
      active = true
      const signal = AbortSignal.any([lifetime.signal, AbortSignal.timeout(8_000)])
      const [dashboard, resources] = await Promise.allSettled([
        loadDashboard(token, signal), loadResources(token, signal),
      ])
      if (lifetime.signal.aborted) return
      const freshness = dashboard.status === 'fulfilled'
        ? trackFreshness(lastSample, dashboard.value.updated_at, Date.now())
        : null
      if (freshness) lastSample = freshness.sample
      setSnapshot(previous => {
        if (dashboard.status === 'rejected') return { ...previous, status: 'error' }
        return {
          dashboard: dashboard.value,
          resources: resources.status === 'fulfilled' ? resources.value : null,
          history: addTrend(previous.history, dashboard.value),
          status: freshness?.stale ? 'stale' : 'ready',
        }
      })
      if (Date.now() - weatherAt >= 60_000) {
        weatherAt = Date.now()
        const weatherSignal = AbortSignal.any([lifetime.signal, AbortSignal.timeout(8_000)])
        void loadWeather(token, weatherSignal).then(
          result => { if (!lifetime.signal.aborted) setWeather(result) },
          () => { if (!lifetime.signal.aborted) setWeather(null) },
        )
      }
      active = false
      if (pending) { pending = false; void refresh() }
    }

    function connect() {
      if (!navigator.onLine) return
      if (sockets.length === 0 || sockets.some(socket => socket.readyState === WebSocket.CLOSED)) {
        sockets.forEach(socket => socket.close())
        const monitoring = watchChannel('monitoring', token)
        const alerts = watchChannel('alerts', token)
        sockets = [monitoring, alerts]
        // Les événements déclenchent une lecture REST des mesures déjà validées côté API.
        monitoring.addEventListener('message', () => {
          if (!lifetime.signal.aborted) { setLive(true); void refresh() }
        })
        monitoring.addEventListener('close', () => {
          if (!lifetime.signal.aborted) setLive(false)
        })
        alerts.addEventListener('message', () => { void refresh() })
      }
    }

    function connectivity() {
      setOnline(navigator.onLine)
      if (!navigator.onLine) {
        sockets.forEach(socket => socket.close())
        setLive(false)
      } else {
        connect()
        void refresh()
      }
    }

    reload.current = () => { connect(); void refresh() }
    reload.current()
    const interval = window.setInterval(reload.current, 10_000)
    window.addEventListener('online', connectivity)
    window.addEventListener('offline', connectivity)
    return () => {
      lifetime.abort()
      sockets.forEach(socket => socket.close())
      window.clearInterval(interval)
      window.removeEventListener('online', connectivity)
      window.removeEventListener('offline', connectivity)
    }
  }, [token])

  return { ...snapshot, weather, online, live, retry }
}
