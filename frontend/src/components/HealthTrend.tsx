import { useState } from 'react'
import { CartesianGrid, Line, LineChart, Tooltip, XAxis, YAxis } from 'recharts'
import { displayTime, metricLabels, metrics } from '../domain/measures'
import type { HealthKey, Trend } from '../types/cockpit'

export default function HealthTrend({ history }: { history: Trend[] }) {
  const [selected, setSelected] = useState<HealthKey>('heart_rate')
  const metric = metricLabels[selected]
  const points = history.map(point => ({ date: point.date, value: point.values[selected] }))
  return <figure className="health-trend">
    <figcaption>Historique LifeBand · {metric.unit}</figcaption>
    <label>Mesure du graphique{' '}
      <select value={selected} onChange={event => {
        const key = metrics.find(key => key === event.target.value)
        if (key) setSelected(key)
      }}>
        {metrics.map(key => <option key={key} value={key}>{metricLabels[key].label}</option>)}
      </select>
    </label>
    <LineChart responsive style={{ width: '100%', height: 190 }} data={points}>
      <CartesianGrid stroke="#e1c9ad" vertical={false} />
      <XAxis dataKey="date" tickFormatter={displayTime} minTickGap={45} />
      <YAxis width={45} domain={['auto', 'auto']} />
      <Tooltip labelFormatter={value => typeof value === 'string' ? displayTime(value) : ''} />
      <Line dataKey="value" name={metric.label} unit={metric.unit} stroke="#b85c38" strokeWidth={3} isAnimationActive={false} />
    </LineChart>
    <details>
      <summary>Consulter les relevés de la courbe</summary>
      <ul>{points.map(point => <li key={point.date}>
        {displayTime(point.date)} · {point.value === null ? 'Indisponible' : point.value + ' ' + metric.unit}
      </li>)}</ul>
    </details>
  </figure>
}
