import { lazy, Suspense, useState } from 'react'
import type { FormEvent } from 'react'
import Panel from '../components/Panel'
import PageIntro from '../components/PageIntro'
import { homeContent } from '../data/homeContent'
import SosControl from '../components/SosControl'
import { displayTime, measureState, metricLabels, metrics, usableNumber } from '../domain/measures'
import { useCockpit } from '../hooks/useCockpit'
import { demoToken, sendSos, simulateHeat } from '../services/cockpitApi'

const HealthTrend = lazy(() => import('../components/HealthTrend'))
const PositionMap = lazy(() => import('../components/PositionMap'))

const links = [
  ['mission', 'Vue d’ensemble', '◈'], ['sante', 'Physiologie', '♡'],
  ['carte', 'Carte', '⌖'], ['ressources', 'Ressources', '◒'],
  ['equipements', 'Équipements', '▣'], ['alertes', 'Alertes', '!'],
]

const devices = [
  ['lifeband', 'LifeBand'], ['qrx16', 'QrX16'], ['ch2019', 'CH2019'],
] as const

const deviceLabels: Record<string, string> = {
  online: 'Opérationnel', offline: 'Hors ligne', following: 'En suivi', returning: 'Retour au camp',
  stopped: 'Arrêté', at_camp: 'Au camp', active: 'Actif', monitoring: 'En surveillance',
}

function valueWithUnit(value: unknown, unit: string) {
  return usableNumber(value) ? value.toLocaleString('fr-FR') + ' ' + unit : 'Indisponible'
}

export default function CockpitPage() {
  const [token, setToken] = useState(demoToken)

  function connect(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const value = new FormData(event.currentTarget).get('token')
    if (typeof value === 'string' && value.trim()) setToken(value.trim())
    event.currentTarget.reset()
  }

  return <div className="cockpit">
    <aside className="cockpit-sidebar">
      <a href="#mission" className="cockpit-brand"><span aria-hidden="true">◈</span> {homeContent.title}</a>
      <nav aria-label="Navigation du cockpit">
        {links.map(([id, label, icon]) => <a key={id} href={'#' + id}><span aria-hidden="true">{icon}</span>{label}</a>)}
      </nav>
    </aside>
    <main className="cockpit-main">
      <CockpitContent key={token} token={token} />
      <details className="cockpit-access">
        <summary>Accès à l’API</summary>
        <form onSubmit={connect}>
          <label>Jeton explorateur <input name="token" type="password" autoComplete="off" required /></label>
          <button type="submit" className="neutral-button">Se connecter</button>
        </form>
      </details>
    </main>
  </div>
}

function CockpitContent({ token }: { token: string }) {
  const { dashboard, resources, weather, history, status, online, live, retry } = useCockpit(token)
  const [simulation, setSimulation] = useState<'idle' | 'pending' | 'error'>('idle')
  const canSend = online && (status === 'ready' || status === 'stale') && dashboard !== null
  const position = dashboard?.position
  const validPosition = position && usableNumber(position.latitude) && usableNumber(position.longitude)
    && Math.abs(position.latitude) <= 90 && Math.abs(position.longitude) <= 180
  const alerts = dashboard?.alerts
  const realWeather = weather?.real_status === 'available' ? weather.real : null
  const unreliableHealth = dashboard && metrics.some(key => measureState(dashboard, key) !== 'normal')

  async function startSimulation() {
    setSimulation('pending')
    try {
      await simulateHeat(token)
      setSimulation('idle')
      retry()
    } catch {
      setSimulation('error')
    }
  }

  return <>
    <div className="cockpit-topbar">
      <span role="status">{!online ? 'Hors connexion' : live && status === 'ready' ? 'Suivi en direct' : 'Suivi par actualisation'}</span>
      <SosControl available={canSend} send={async () => {
        await sendSos(token, dashboard!)
        retry()
      }} />
    </div>
    <header className="mission-hero" id="mission">
      <PageIntro title={dashboard?.mission.name ?? 'Cockpit d’expédition'} description={dashboard?.mission.region ?? homeContent.description} />
      {dashboard && <p>Jour {dashboard.mission.day} / {dashboard.mission.total_days} · {dashboard.scenario_label}</p>}
      {dashboard?.simulated && <strong className="simulation-label">Données de mission simulées</strong>}
    </header>
    <div className="cockpit-freshness">
      {status === 'loading' && online && <p role="status">Chargement des données de mission…</p>}
      {dashboard && <p>Dernier relevé reçu · <time dateTime={dashboard.updated_at}>{displayTime(dashboard.updated_at)}</time></p>}
      {(!online || status === 'error' || status === 'stale') && <p role="alert">Données non actualisées · Danger non écarté.</p>}
      {status === 'error' && online && <button className="neutral-button" onClick={retry}>Réessayer l’API</button>}
    </div>
    <div className="cockpit-grid">
      <Panel title="Alertes de mission" id="alertes">
        {!alerts && <p>Alertes indisponibles.</p>}
        {alerts?.length === 0 && <p>{online && status === 'ready' ? 'Aucune alerte reçue.' : 'Dernier état non actualisé.'}</p>}
        <ul className="alert-list">{alerts?.map(alert => <li key={alert.id} data-critical={alert.severity === 'critical'}>
          <strong>{alert.severity === 'critical' ? 'Critique · ' : ''}{alert.title}</strong>
          <p>{alert.description}</p>
          <small>{alert.source} · {displayTime(alert.created_at)}{alert.simulated ? ' · Simulé' : ''}</small>
        </li>)}</ul>
      </Panel>
      <Panel title="Suivi physiologique" id="sante">
        {unreliableHealth && <p>Mesures incomplètes ou invalides · Danger non écarté.</p>}
        <div className="metric-grid">{metrics.map(key => {
          const state = dashboard ? measureState(dashboard, key) : 'unavailable'
          const meta = metricLabels[key]
          return <div className="metric" key={key}>
            <span>{meta.label}</span>
            <strong>{state === 'normal' ? valueWithUnit(dashboard?.health[key], meta.unit)
              : state === 'invalid' ? 'Mesure invalide' : 'Indisponible'}</strong>
            {(dashboard?.simulated || dashboard?.health.simulated) && <small>LifeBand · Simulé</small>}
          </div>
        })}</div>
        {history.length < 2 ? <p>En attente de plusieurs relevés pour tracer la courbe.</p>
          : <Suspense fallback={<p role="status">Chargement du graphique…</p>}>
            <HealthTrend history={history} />
          </Suspense>}
        {dashboard?.simulated && <button className="neutral-button" disabled={!canSend || simulation === 'pending'} onClick={() => void startSimulation()}>
          Simuler un dépassement
        </button>}
        {simulation === 'error' && <p role="alert">La simulation n’a pas pu être activée.</p>}
      </Panel>
      <Panel title="Position et météo" id="carte">
        {validPosition ? <>
          <Suspense fallback={<p role="status">Chargement de la carte…</p>}>
            <PositionMap latitude={position.latitude} longitude={position.longitude} />
          </Suspense>
          <p>Position {position.simulated || dashboard?.simulated ? 'simulée' : 'de l’explorateur'} · {position.latitude.toFixed(4)}, {position.longitude.toFixed(4)}</p>
        </> : <p>Position indisponible.</p>}
        <p>{realWeather ? 'Open-Meteo · ' + valueWithUnit(realWeather.temperature, '°C') : 'Météo Open-Meteo indisponible.'}</p>
        {realWeather?.observed_at && <p>Observation Open-Meteo · {realWeather.observed_at}</p>}
        <p>Température de mission · {valueWithUnit(dashboard?.environment.air_temperature, '°C')}{dashboard?.simulated || dashboard?.environment.simulated ? ' · Simulé' : ''}</p>
      </Panel>
      <Panel title="Ressources vitales" id="ressources">
        {resources ? <ul className="resource-list">{resources.items.map(resource => <li key={resource.kind}>
          <div><strong>{resource.label}</strong><span>{valueWithUnit(resource.percent, '%')}</span></div>
          {resource.status === 'critical' && <strong className="critical-text">Niveau critique</strong>}
          {resource.status === 'warning' && <strong>Niveau bas</strong>}
          {usableNumber(resource.percent) && <progress aria-label={resource.label} max={100} value={resource.percent} />}
          {resources.simulated && <small>Simulé</small>}
        </li>)}</ul> : <p>Ressources indisponibles.</p>}
      </Panel>
      <Panel title="Équipements connectés" id="equipements">
        <ul className="device-list">{devices.map(([key, name]) => {
          const device = dashboard?.devices[key]
          return <li key={key}><strong>{name}</strong>
            <span>{device ? deviceLabels[device.status] ?? device.status : 'Indisponible'}</span>
            {key === 'qrx16' && device && <small>Batterie · {valueWithUnit(device.battery_percent, '%')}</small>}
            {device?.snake_detected && <strong className="critical-text">Détection périmétrique</strong>}
            {(device?.simulated || (device && dashboard?.simulated)) && <small>Simulé</small>}
          </li>
        })}</ul>
      </Panel>
    </div>
  </>
}
