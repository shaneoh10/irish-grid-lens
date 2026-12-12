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
import { mergeSeries } from '../lib/series'

export function WindSolarChart() {
  const wind = useSeries('wind')
  const solar = useSeries('solar')

  const rows = useMemo(
    () => mergeSeries({ wind: wind.data?.points, solar: solar.data?.points }),
    [wind.data, solar.data],
  )

  if (wind.isPending || solar.isPending) return <p className="muted">Loading wind and solar…</p>
  if (wind.isError || solar.isError)
    return <p className="muted">Couldn't load wind and solar data.</p>

  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={rows} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e6ec" />
          <XAxis dataKey="time" tickFormatter={formatTick} minTickGap={56} />
          <YAxis unit=" MW" width={80} />
          <Tooltip
            labelFormatter={(label) => formatTick(String(label))}
            formatter={(value) => `${Number(value).toLocaleString()} MW`}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="wind"
            name="Wind"
            stroke="#0ea5e9"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="solar"
            name="Solar"
            stroke="#f59e0b"
            dot={false}
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
