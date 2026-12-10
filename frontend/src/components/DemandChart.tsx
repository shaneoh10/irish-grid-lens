import { useMemo } from 'react'
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { useSeries } from '../hooks/useGrid'
import { formatTick } from '../lib/format'

interface Row {
  time: string
  demand?: number
  forecast?: number
}

export function DemandChart() {
  const demand = useSeries('demand')
  const forecast = useSeries('forecast')

  const rows = useMemo(() => {
    const byTime = new Map<string, Row>()
    for (const p of demand.data?.points ?? []) {
      byTime.set(p.time, { time: p.time, demand: p.value })
    }
    for (const p of forecast.data?.points ?? []) {
      byTime.set(p.time, { ...(byTime.get(p.time) ?? { time: p.time }), forecast: p.value })
    }
    return [...byTime.values()].sort((a, b) => a.time.localeCompare(b.time))
  }, [demand.data, forecast.data])

  if (demand.isPending || forecast.isPending) return <p className="muted">Loading demand…</p>
  if (demand.isError || forecast.isError) return <p className="muted">Couldn't load demand data.</p>

  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={rows} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e6ec" />
          <XAxis dataKey="time" tickFormatter={formatTick} minTickGap={56} />
          <YAxis unit=" MW" width={80} domain={['auto', 'auto']} />
          <Tooltip
            labelFormatter={(label) => formatTick(String(label))}
            formatter={(value) => `${Number(value).toLocaleString()} MW`}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="demand"
            name="Actual"
            stroke="#14a76c"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="forecast"
            name="Forecast"
            stroke="#6366f1"
            dot={false}
            strokeWidth={2}
            strokeDasharray="5 4"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
