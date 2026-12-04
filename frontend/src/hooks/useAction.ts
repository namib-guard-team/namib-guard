import { useRef, useState } from 'react'
import { errorMessage } from '../services/api'

export function useAction() {
  const guard = useRef(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  async function run<T>(action: () => Promise<T>, confirm: (result: T) => void) {
    if (guard.current || !navigator.onLine) return
    guard.current = true
    setPending(true)
    setError('')
    try {
      confirm(await action())
    } catch (cause) {
      setError(errorMessage(cause))
    } finally {
      guard.current = false
      setPending(false)
    }
  }
  return { run, pending, error }
}
