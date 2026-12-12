import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { useSeries } from '../hooks/useGrid'
import { formatTick } from '../lib/format'

export function Co2Chart() {
  const { data, isPending, isError } = useSeries('co2')

  if (isPending) return <p className="muted">Loading CO₂ emissions…</p>
  if (isError) return <p className="muted">Couldn't load CO₂ emissions.</p>

  const unit = data.unit

  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={data.points} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e6ec" />
          <XAxis dataKey="time" tickFormatter={formatTick} minTickGap={56} />
          <YAxis
            width={80}
            label={{ value: unit, angle: -90, position: 'insideLeft', offset: 10 }}
          />
          <Tooltip
            labelFormatter={(label) => formatTick(String(label))}
            formatter={(value) => [`${Number(value).toLocaleString()} ${unit}`, 'CO₂ emissions']}
          />
          <Line
            type="monotone"
            dataKey="value"
            name="CO₂ emissions"
            stroke="#6b7280"
            dot={false}
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
