import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Plus, Globe2, ArrowUpRight, Columns2, GitFork, History, ChevronDown } from 'lucide-react'
import '@fontsource-variable/inter'
import '@fontsource-variable/manrope'
import './style.css'
import AnalysisForm from './AnalysisForm'
import Graph from './Graph'

function RegimeHeading({ regime }) {
  const count = regime.paths.length
  return (
    <>
      <small>
        <Globe2 /> Regime
        <span className="chain-count">
          <GitFork /> {count} {count === 1 ? 'chain' : 'chains'}
        </span>
      </small>
      <strong>{regime.name}</strong>
    </>
  )
}

function Comparison({ data, openChain }) {
  return (
    <div className="comparison" aria-label="Regime comparison">
      {data.regimes.map((regime, index) => (
        <section key={index} data-regime={index} aria-label={regime.name}>
          <div className="regime-heading">
            <RegimeHeading regime={regime} />
            <p>{regime.description}</p>
          </div>
          <Verdict regime={regime} hypothesis={data.hypothesis} />
          {regime.paths.length === 0 && <p>No plausible chains found.</p>}
          {regime.paths.map((path, row) => (
            <button key={row} onClick={() => openChain(index, row)}>
              <small>Chain {row + 1}</small>
              {path.slice(1, -1).map((step, i) => (
                <span className="via" key={i}>
                  {step.name}
                </span>
              ))}
              <strong>{path.at(-1).name}</strong>
              <span>{path.at(-1).description}</span>
              <span className="inspect">
                Inspect chain <ArrowUpRight />
              </span>
            </button>
          ))}
        </section>
      ))}
    </div>
  )
}

function Verdict({ regime, hypothesis }) {
  if (!hypothesis || (!regime.rejected && !regime.paths.length)) return null
  return (
    <p className={regime.rejected ? 'notice' : 'supported'}>
      {regime.rejected
        ? 'Hypothesis unlikely. Any chains shown are alternatives.'
        : 'The first chain supports the hypothesis.'}
    </p>
  )
}

function Explorer({ data }) {
  const [index, setIndex] = useState(0)
  const [compare, setCompare] = useState(false)
  const [focus, setFocus] = useState(null)
  const regime = data.regimes[index]
  function show(index, row = null) {
    setIndex(index)
    setFocus(row)
    setCompare(false)
  }
  return (
    <main className="wrap">
      <div className="row title">
        <h1>{data.event.name}</h1>
        {data.regimes.length > 1 && (
          <button className="compare" aria-pressed={compare} onClick={() => setCompare(!compare)}>
            {compare ? (
              <>
                <GitFork />
                Back to map
              </>
            ) : (
              <>
                <Columns2 />
                Compare regimes
              </>
            )}
          </button>
        )}
      </div>
      {data.hypothesis && (
        <p className="hypothesis">
          <b>Hypothesis</b> {data.hypothesis.description}
        </p>
      )}
      {compare ? (
        <Comparison data={data} openChain={show} />
      ) : (
        <section className="board" aria-label="Causal map" data-regime={index}>
          {data.regimes.length > 1 ? (
            <nav aria-label="Switch regimes">
              {data.regimes.map((r, i) => (
                <button
                  key={i}
                  className="regime-heading"
                  data-regime={i}
                  aria-pressed={index === i}
                  aria-controls="regime-map"
                  aria-describedby={index === i ? 'regime-description' : undefined}
                  onClick={() => show(i)}
                >
                  <RegimeHeading regime={r} />
                </button>
              ))}
            </nav>
          ) : (
            regime && (
              <div className="regime-heading">
                <RegimeHeading regime={regime} />
              </div>
            )
          )}
          <div id="regime-map" role="region" aria-label={regime?.name || 'Analysis'}>
            <Graph key={index} event={data.event} regime={regime} focus={focus}>
              {regime && <Verdict hypothesis={data.hypothesis} regime={regime} />}
            </Graph>
          </div>
        </section>
      )}
      <footer>AI-generated scenarios. Verify assumptions before relying on them.</footer>
    </main>
  )
}

function App() {
  const [examples, setExamples] = useState([
    'A ceasefire takes hold, oil prices fall.',
    'The Fed cuts interest rates.',
    'Nvidia beats earnings estimates, shares rally.',
  ])
  useEffect(() => {
    fetch('/api/examples', { method: 'POST' })
      .then((response) => response.json())
      .then((lines) => {
        if (Array.isArray(lines) && lines.length === 3) setExamples(lines)
      })
      .catch(() => {}) // Leave the built-in examples in place when offline.
  }, [])
  const [profile, setProfile] = useState({ level: 'Intermediate', custom: '' })
  const [runs, setRuns] = useState([])
  const [active, setActive] = useState(0)
  const [open, setOpen] = useState(false)
  function load(value) {
    setActive(runs.length)
    setRuns([...runs, value])
    setOpen(false)
  }
  const form = (
    <AnalysisForm
      examples={examples}
      profile={profile}
      setProfile={setProfile}
      close={runs.length ? () => setOpen(false) : undefined}
      complete={load}
    />
  )
  return (
    <>
      <header>
        <div className="wrap row">
          <div className="brand">
            <span className="mark">
              <b />
              <b />
              <b />
            </span>
            Domino
          </div>
          <div className="actions">
            {runs.length > 1 && (
              <label className="history">
                <History /> History <ChevronDown />
                <select
                  aria-label="Analysis history"
                  value={active}
                  onChange={(e) => setActive(Number(e.target.value))}
                >
                  {runs.map((run, i) => (
                    <option key={i} value={i}>
                      Analysis {i + 1} — {run.event.name}
                    </option>
                  ))}
                </select>
              </label>
            )}
            {runs.length > 0 && (
              <button className="primary" onClick={() => setOpen(true)}>
                <Plus /> New analysis
              </button>
            )}
          </div>
        </div>
      </header>
      {runs.length ? (
        <Explorer key={active} data={runs[active]} />
      ) : (
        <main className="start">{form}</main>
      )}
      {open && form}
    </>
  )
}

createRoot(document.getElementById('root')).render(<App />)
