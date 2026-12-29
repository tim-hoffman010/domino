import React, { useState } from 'react'
import { ArrowRight, X, LoaderCircle, ChevronDown } from 'lucide-react'

export default function AnalysisForm({ close, complete, examples, profile, setProfile }) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const { level, custom } = profile
  const investorProfile = level === 'Custom' ? custom.trim() : level + ' investor'
  const canRun = !busy && text.trim().length > 0 && investorProfile.length > 0

  async function run(e) {
    e.preventDefault()
    if (!canRun) return
    setError('')
    setBusy(true)
    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text.trim(), investor_profile: investorProfile }),
      })
      if (response.status === 504) throw Error('Analysis timed out. Try a narrower scenario.')
      if (!response.headers.get('content-type')?.includes('application/json')) {
        throw Error('Unexpected server response. Refresh the page and try again.')
      }
      const data = await response.json()
      if (!response.ok) throw Error(data.error)
      complete(data)
    } catch (err) {
      setError(err.message || 'Could not reach the server.')
      setBusy(false)
    }
  }
  const form = (
    <form onSubmit={run}>
      {close ? (
        <div className="row">
          <h2 id="dialog-title">New analysis</h2>
          <button type="button" aria-label="Close" disabled={busy} onClick={close}>
            <X />
          </button>
        </div>
      ) : (
        <h1>What could move markets?</h1>
      )}
      <div className="analysis-fields">
        <div className="prompt">
          <textarea
            aria-label="Event or market hypothesis"
            aria-describedby={text ? undefined : 'examples'}
            id="hypothesis"
            autoFocus
            maxLength={2000}
            disabled={busy}
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
          <ul
            id="examples"
            aria-label="Example inputs"
            style={{ visibility: text ? 'hidden' : 'visible' }}
          >
            {examples.map((line) => (
              <li key={line}>“{line}”</li>
            ))}
          </ul>
        </div>
        <div className="analysis-options">
          <label className="profile">
            <span>Investor profile</span>
            <select
              value={level}
              disabled={busy}
              onChange={(e) => setProfile({ ...profile, level: e.target.value })}
            >
              <option>Beginner</option>
              <option>Intermediate</option>
              <option>Advanced</option>
              <option>Custom</option>
            </select>
            <ChevronDown aria-hidden="true" />
          </label>
          {level === 'Custom' && (
            <textarea
              className="custom-profile"
              aria-label="Custom investor profile"
              placeholder="Your investing experience and the products you trade"
              value={custom}
              onChange={(e) => setProfile({ ...profile, custom: e.target.value })}
              disabled={busy}
              maxLength={2000}
              rows={2}
              required
            />
          )}
          <button className="primary" disabled={!canRun}>
            {busy ? (
              <>
                <LoaderCircle className="spin" />
                Analyzing…
              </>
            ) : (
              <>
                Run analysis <ArrowRight />
              </>
            )}
          </button>
        </div>
      </div>
      {busy && (
        <p role="status">
          Building scenarios and testing causal paths. This can take several minutes.
        </p>
      )}
      {error && <p role="alert">{error}</p>}
    </form>
  )
  if (!close) return form
  return (
    <dialog
      aria-labelledby="dialog-title"
      ref={(el) => {
        if (el && !el.open) el.showModal()
      }}
      onCancel={(e) => (busy ? e.preventDefault() : close())}
    >
      {form}
    </dialog>
  )
}
