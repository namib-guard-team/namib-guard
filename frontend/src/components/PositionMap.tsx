import { useEffect, useRef, useState } from 'react'
import { circleMarker, map, tileLayer, type CircleMarker, type Map } from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Position } from '../types/cockpit'

export default function PositionMap({ latitude, longitude }: Position) {
  const element = useRef<HTMLDivElement>(null)
  const leaflet = useRef<{ view: Map; marker: CircleMarker } | null>(null)
  const [tileError, setTileError] = useState(false)

  useEffect(() => {
    const view = map(element.current!, { scrollWheelZoom: false })
    const tiles = tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      maxZoom: 19,
    }).on('tileerror', () => setTileError(true)).on('load', () => {
      if (tiles.getContainer()?.querySelector('.leaflet-tile-loaded')) setTileError(false)
    }).addTo(view)
    const marker = circleMarker([0, 0], { color: '#282828', fillColor: '#f59e32', fillOpacity: 1, radius: 8 })
    leaflet.current = { view, marker }
    return () => { view.remove(); leaflet.current = null }
  }, [])

  useEffect(() => {
    const { view, marker } = leaflet.current!
    if (!view.getZoom()) view.setView([latitude, longitude], 12)
    marker.setLatLng([latitude, longitude]).addTo(view)
  }, [latitude, longitude])

  return <>
    <div ref={element} className="cockpit-map" role="region" aria-label="Carte interactive de l’explorateur" />
    {tileError && <p role="status">Fond cartographique indisponible.</p>}
  </>
}
