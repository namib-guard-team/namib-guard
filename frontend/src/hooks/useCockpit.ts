import { useCallback, useEffect, useRef, useState } from 'react'
import { addTrend, trackFreshness } from '../domain/measures'
import { loadDashboard, loadResources, loadWeather, watchChannel } from '../services/cockpitApi'
import { demoToken } from '../services/api'
import { reconnectingSocket } from '../services/reconnect'
import { readCache, saveCache } from '../services/readCache'
import type { Dashboard, Resources, Trend, Weather } from '../types/cockpit'

type Snapshot = {
  dashboard: Dashboard | null
  resources: Resources | null
  history: Trend[]
  status: 'loading' | 'ready' | 'stale' | 'cached' | 'error'
}

type Consultable = Pick<Snapshot, 'dashboard' | 'resources'>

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
    const cacheKey = token === demoToken ? 'cockpit-demo' : undefined
    let currentRead: AbortController | undefined
    let active = false
    let pending = false
    let weatherAt = -Infinity
    let lastSample: { date: string; receivedAt: number } | null = null

    async function restore() {
      if (!cacheKey) return
      const cached = await readCache<Consultable>(cacheKey)
      if (cached && !lifetime.signal.aborted) {
        setSnapshot(previous => previous.dashboard ? previous : {
          ...cached.value, history: [], status: 'cached',
        })
      }
    }

    async function refresh() {
      if (lifetime.signal.aborted || !navigator.onLine) return
      if (active) { pending = true; return }
      active = true
      currentRead = new AbortController()
      const current = currentRead.signal
      const signal = AbortSignal.any([lifetime.signal, current])
      try {
        const [dashboard, resources] = await Promise.allSettled([
          loadDashboard(token, signal), loadResources(token, signal),
        ])
        if (signal.aborted) return
        if (dashboard.status === 'rejected') {
          setSnapshot(previous => ({ ...previous, status: 'error' }))
          void restore()
          return
        }
        const data = dashboard.value
        const resourceData = resources.status === 'fulfilled' ? resources.value : null
        const freshness = trackFreshness(lastSample, data.updated_at, Date.now())
        lastSample = freshness.sample
        setSnapshot(previous => ({
          dashboard: data, resources: resourceData, history: addTrend(previous.history, data),
          status: freshness.stale ? 'stale' : 'ready',
        }))
        if (cacheKey && data.simulated) {
          // Les alertes et les jetons ne sont pas conservés hors connexion.
          void saveCache(cacheKey, { dashboard: { ...data, alerts: [] }, resources: resourceData })
        }
        if (Date.now() - weatherAt >= 60_000) {
          weatherAt = Date.now()
          void loadWeather(token, signal).then(
            result => { if (!signal.aborted) setWeather(result) },
            () => { if (!signal.aborted) setWeather(null) },
          )
        }
      } finally {
        active = false
        if (pending) { pending = false; void refresh() }
      }
    }

    const monitoring = reconnectingSocket({
      open: () => watchChannel('monitoring', token),
      message: () => { setLive(true); void refresh() },
      unavailable: () => setLive(false),
    })
    const alerts = reconnectingSocket({
      open: () => watchChannel('alerts', token),
      message: () => { void refresh() },
      unavailable: () => {},
    })

    function connectivity() {
      setOnline(navigator.onLine)
      if (!navigator.onLine) {
        currentRead?.abort()
        monitoring.stop()
        alerts.stop()
        setLive(false)
        void restore()
      } else {
        monitoring.start()
        alerts.start()
        void refresh()
      }
    }

    reload.current = () => { void refresh() }
    connectivity()
    const interval = window.setInterval(reload.current, 10_000)
    window.addEventListener('online', connectivity)
    window.addEventListener('offline', connectivity)
    return () => {
      lifetime.abort()
      monitoring.stop()
      alerts.stop()
      window.clearInterval(interval)
      window.removeEventListener('online', connectivity)
      window.removeEventListener('offline', connectivity)
    }
  }, [token])

  return { ...snapshot, weather, online, live, retry }
}
