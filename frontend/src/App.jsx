import { useState } from 'react'
import { mask } from './mask'
import { submitPrompt } from './api'

const session_id = crypto.randomUUID()
// Fictional demo clues. Send them in order.
const SAMPLES = [
  "I'm working on Project Orion.",
  'We are collaborating with Supplier Y on Project Orion.',
  'Project Orion is expected to launch in September.',
  'Supplier Y is handling the hardware.',
]

export default function App() {
  const [text, setText] = useState('')
  const [employee, setEmployee] = useState('emp-01')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const masked = mask(text)

  // Count what was hidden, by type, without showing the values.
  const hidden = {}
  for (const [, type] of masked.matchAll(/\[(SUPPLIER|PROJECT|COMPANY|KEY|PASSWORD|EMAIL)(?:_\d+)?\]/g)) {
    hidden[type] = (hidden[type] ?? 0) + 1
  }
  const linked = result?.events.filter((e) => e.startsWith('Connects')).length
  const created = result?.events.filter((e) => e.startsWith('New relationship')).length

  function edit(value) {
    setText(value)
    setResult(null)
    setError('')
  }

  async function send(confirm = false) {
    setBusy(true)
    setError('')
    try {
      // Only the masked text leaves the browser.
      setResult(await submitPrompt({ employee_id: employee, session_id, masked_prompt: masked, confirm }))
    } catch (e) {
      setError(`Not sent (${e.message}). Please try again.`)
    }
    setBusy(false)
  }

  const title = result?.ai_response ? 'Sent' : result?.decision === 'block' ? 'Held: not sent' : 'Not sent yet'

  return (
    <main>
      <h1>MOSAIC AI</h1>
      <p>
        {SAMPLES.map((s, i) => (
          <button key={s} disabled={busy} onClick={() => edit(s)} style={{ marginRight: '.5rem' }}>Sample {i + 1}</button>
        ))}
      </p>
      <p>
        <label>Demo employee{' '}
          <select value={employee} onChange={(e) => { setEmployee(e.target.value); setResult(null) }}>
            <option>emp-01</option><option>emp-02</option><option>emp-03</option>
          </select>
        </label>
      </p>
      <label htmlFor="prompt">Your prompt</label>
      <textarea id="prompt" rows="5" value={text} disabled={busy} onChange={(e) => edit(e.target.value)} />
      <p>
        Hidden before sending:{' '}
        {Object.entries(hidden).map(([type, n]) => `${n} ${type.toLowerCase()}`).join(', ') || 'nothing detected'}
      </p>
      <details>
        <summary>View what gets sent</summary>
        <div className="preview">{masked}</div>
      </details>
      <button onClick={() => send()} disabled={busy || !text.trim()}>
        {busy ? 'Checking…' : 'Send redacted prompt'}
      </button>
      {error && <p role="alert">{error}</p>}

      {result && (
        <section className={result.decision} role="status">
          <h2>{result.decision.toUpperCase()}: {title}</h2>
          <p>Risk score: {result.risk_score} out of 100</p>
          {result.warning && <p>{result.warning}</p>}
          {result.decision !== 'allow' && (
            <p><strong>Why:</strong> this prompt links to {linked} detail(s) shared earlier and adds {created} new connection(s).</p>
          )}
          <ul>{result.events.map((e) => <li key={e}>{e}</li>)}</ul>
          {result.ai_response && <p className="preview">{result.ai_response}</p>}
          {!result.ai_response && (
            <>
              <button onClick={() => edit(result.safer_prompt)}>Use safer version</button>{' '}
              {result.decision === 'warn' && <button onClick={() => send(true)} disabled={busy}>Send anyway</button>}
            </>
          )}
        </section>
      )}
    </main>
  )
}
