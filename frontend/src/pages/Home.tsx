const currentYear = new Date().getFullYear()

export function Home() {
  return (
    <div className="layout">
      <header className="header">
        <div className="brand">
          Grid<span>Lens</span>
        </div>
      </header>

      <main className="hero">
        <span className="badge">Coming soon</span>
        <h1>Ireland's electricity grid, live.</h1>
        <p>
          Generation mix, demand, CO₂ intensity and wholesale prices for the
          Irish grid. We're building it right now.
        </p>
      </main>

      <footer className="footer">
        © {currentYear} Irish Grid Lens
      </footer>
    </div>
  )
}