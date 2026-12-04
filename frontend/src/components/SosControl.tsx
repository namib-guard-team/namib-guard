import { useEffect, useRef, useState } from 'react'

export default function SosControl({ available, send }: { available: boolean; send: () => Promise<void> }) {
  const [state, setState] = useState<'idle' | 'confirm' | 'sending' | 'sent' | 'error'>('idle')
  const trigger = useRef<HTMLButtonElement>(null)
  const cancel = useRef<HTMLButtonElement>(null)

  const queued = useRef(false)

  useEffect(() => {
    // L’ouverture volontaire place le focus sur l’action sans envoi.
    if (state === 'confirm') cancel.current?.focus()
  }, [state])

  async function confirm() {
    if (!available || queued.current) return
    queued.current = true
    setState('sending')
    try {
      await send()
      setState('sent')
    } catch {
      setState('error')
    } finally {
      queued.current = false
    }
  }

  return <div className="sos-control">
    <button type="button" ref={trigger} className="danger-button" disabled={!available || state === 'sending'} onClick={() => setState('confirm')}>
      SOS
    </button>
    {state === 'confirm' && <div className="sos-confirm" role="group" aria-label="Confirmation du SOS">
      <p>Envoyer une demande d’assistance au QG de démonstration ? Aucun service de secours réel ne sera contacté.</p>
      <button type="button" ref={cancel} className="neutral-button" onClick={() => { setState('idle'); trigger.current?.focus() }}>Annuler</button>
      <button type="button" className="danger-button" disabled={!available} onClick={() => void confirm()}>Confirmer le SOS</button>
    </div>}
    {state === 'sending' && <p role="status">Envoi en cours…</p>}
    {state === 'sent' && <p role="status">SOS enregistré par le QG de démonstration.</p>}
    {state === 'error' && <p role="alert">Envoi du SOS non confirmé.</p>}
  </div>
}
