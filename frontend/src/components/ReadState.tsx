import { useEffect } from 'react'
import { LithaLoader } from 'namib-guard-litha-loader'
import 'namib-guard-litha-loader/style.css'

export default function ReadState({ state, online, error, savedAt, refresh }: {
  state: 'loading' | 'ready' | 'stale'; online: boolean; error: string; savedAt?: number; refresh: () => void
}) {
  useEffect(() => {
    if (state !== 'loading' || !online) return
    const loader = new LithaLoader({ title: 'Chargement des données de mission' })
    const timer = window.setTimeout(() => loader.start(), 350)
    return () => {
      window.clearTimeout(timer)
      loader.destroy()
    }
  }, [state, online])

  return <>
    {state === 'loading' && <p role="status">Chargement…</p>}
    {!online && <p role="status">Hors connexion · consultation uniquement.</p>}
    {state === 'stale' && <p role="alert">{savedAt ? 'Copie non actualisée.' : 'Données indisponibles.'} Danger non écarté.</p>}
    {savedAt && <p>Dernière réception · {new Date(savedAt).toLocaleString('fr-FR')}</p>}
    {error && <p role="alert">{error} <button className="neutral-button" onClick={refresh}>Réessayer la lecture</button></p>}
  </>
}
