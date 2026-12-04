import { useCallback, useEffect, useState } from 'react'
import { errorMessage } from '../services/api'
import { readCache, saveCache, type Cached } from '../services/readCache'
import { useOnline } from './useOnline'

export function useRead<T>(load: (signal: AbortSignal) => Promise<T>, cacheKey?: string) {
  const online = useOnline()
  const [snapshot, setSnapshot] = useState<Cached<T>>()
  const [state, setState] = useState<'loading' | 'ready' | 'stale'>('loading')
  const [error, setError] = useState('')
  const [revision, setRevision] = useState(0)
  const refresh = useCallback(() => setRevision(value => value + 1), [])
  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    async function read() {
      setState(online ? 'loading' : 'stale')
      setError('')
      try {
        if (online) {
          const value = await load(signal)
          if (signal.aborted) return
          const savedAt = Date.now()
          setSnapshot({ value, savedAt })
          setState('ready')
          if (cacheKey) void saveCache(cacheKey, value, savedAt)
          return
        }
      } catch (cause) {
        if (signal.aborted) return
        setError(errorMessage(cause))
        setState('stale')
      }
      const cached = cacheKey ? await readCache<T>(cacheKey) : undefined
      if (!signal.aborted && cached) setSnapshot(current => current ?? cached)
    }
    void read()
    return () => controller.abort()
  }, [load, cacheKey, online, revision])
  return {
    snapshot, online, state, error,
    refresh,
  }
}
