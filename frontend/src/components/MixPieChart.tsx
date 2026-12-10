import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'

import { useCurrentMix } from '../hooks/useGrid'

const FUELS: Record<string, { label: string; color: string }> = {
  renewables: { label: 'Renewables', color: '#14a76c' },
  gas: { label: 'Gas', color: '#f59e0b' },
  coal: { label: 'Coal', color: '#4b5563' },
  other_fossil: { label: 'Other fossil', color: '#9ca3af' },
  net_import: { label: 'Net import', color: '#6366f1' },
}

export function MixPieChart() {
  const { data, isPending, isError } = useCurrentMix()

  if (isPending) return <p className="muted">Loading generation mix…</p>
  if (isError) return <p className="muted">Couldn't load the generation mix.</p>

  // Net import is 0% when Ireland is exporting, so drop empty slices
  const slices = data.shares
    .filter((s) => s.percent > 0)
    .map((s) => ({
      name: FUELS[s.fuel]?.label ?? s.fuel,
      color: FUELS[s.fuel]?.color ?? '#9ca3af',
      percent: s.percent,
    }))

  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={280}>
        <PieChart>
          <Pie data={slices} dataKey="percent" nameKey="name" innerRadius={60} outerRadius={100}>
            {slices.map((s) => (
              <Cell key={s.name} fill={s.color} />
            ))}
          </Pie>
          <Tooltip formatter={(value) => `${Number(value).toFixed(1)}%`} />
        </PieChart>
      </ResponsiveContainer>
      <ul className="legend">
        {slices.map((s) => (
          <li key={s.name}>
            <span className="dot" style={{ background: s.color }} />
            {s.name} {s.percent.toFixed(1)}%
          </li>
        ))}
      </ul>
    </div>
  )
}
