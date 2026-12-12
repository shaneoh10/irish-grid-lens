import { Co2Chart } from '../components/Co2Chart'
import { DemandChart } from '../components/DemandChart'
import { MixPieChart } from '../components/MixPieChart'
import { WindSolarChart } from '../components/WindSolarChart'
import { useCurrentMix, useSeries } from '../hooks/useGrid'
import { formatClock } from '../lib/format'

export function Dashboard() {
  const mix = useCurrentMix()
  const demand = useSeries('demand')

  const latestDemand = demand.data?.points.at(-1)

  return (
    <div className="layout">
      <header className="header">
        <div className="brand">
          Irish Grid<span>Lens</span>
        </div>
      </header>

      <main className="dashboard">
        <section className="stats">
          <div className="card">
            <div className="stat-label">Renewables Now</div>
            <div className="stat-value">
              {mix.data ? `${mix.data.renewable_percent.toFixed(1)}%` : '–'}
            </div>
            {mix.data && <div className="muted">as of {formatClock(mix.data.time)}</div>}
          </div>
          <div className="card">
            <div className="stat-label">System Demand</div>
            <div className="stat-value">
              {latestDemand ? `${Math.round(latestDemand.value).toLocaleString()} MW` : '–'}
            </div>
            {latestDemand && <div className="muted">as of {formatClock(latestDemand.time)}</div>}
          </div>
        </section>

        <section className="card">
          <h2>Generation Fuel Mix</h2>
          <MixPieChart />
        </section>

        <section className="card">
          <h2>Demand: Actual vs Forecast</h2>
          <DemandChart />
        </section>

        <section className="card">
          <h2>Wind and Solar Generation</h2>
          <WindSolarChart />
        </section>

        <section className="card">
          <h2>CO₂ Emissions</h2>
          <Co2Chart />
        </section>
      </main>

      <footer className="footer">Data: EirGrid. Times shown in Irish time.</footer>
    </div>
  )
}
