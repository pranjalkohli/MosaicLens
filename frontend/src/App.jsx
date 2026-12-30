import { useState } from 'react'
import { mask } from './mask'
import { checkPrompt } from './api'

const session_id = crypto.randomUUID()
const TITLES = { allow: 'Safe to use', warn: 'Think before sending', block: 'Held: do not send this' }

// Fictional demo clues. Check them in order.
const SAMPLES = [
  'Draft an email to Acme asking for a sample shipment.',
  'Write a teaser line for Project Kite, launching in March.',
  'Summarise our meeting with Nimbus Labs about delivery terms.',
]

export default function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const masked = mask(text)

  function edit(value) {
    setText(value)
    setResult(null)
    setError('')
  }

  async function check() {
    setBusy(true)
    setError('')
    try {
      // Only the masked text leaves the browser.
      setResult(await checkPrompt({ employee_id: 'emp-01', session_id, masked_prompt: masked }))
    } catch (e) {
      setError(`Check failed (${e.message}). Don't send the prompt yet.`)
    }
    setBusy(false)
  }

  return (
    <main>
      <h1>MOSAIC AI</h1>
      <p>Check your prompt before you paste it into an AI tool.</p>

      <p>
        {SAMPLES.map((sample, i) => (
          <button key={i} type="button" disabled={busy} onClick={() => edit(sample)}
            style={{ marginRight: '.5rem' }}>Sample {i + 1}</button>
        ))}
      </p>

      <label htmlFor="prompt">Your prompt</label>
      <textarea id="prompt" rows="6" value={text} disabled={busy}
        onChange={(e) => edit(e.target.value)}
        placeholder="Draft an email to Acme about Project Kite" />

      <h2>What gets sent</h2>
      <div className="preview">
        {masked.split(/(\[[A-Z_0-9]+\])/).map((part, i) =>
          i % 2 ? <mark key={i}>{part}</mark> : part)}
      </div>

      <button onClick={check} disabled={busy || !text.trim()}>
        {busy ? 'Checking…' : 'Check prompt'}
      </button>
      {error && <p role="alert">{error}</p>}

      {result && (
        <section className={result.decision} role="status">
          <h2>{TITLES[result.decision]}</h2>
          <p>Risk score: {result.risk_score} out of 100</p>
          {result.warning && <p>{result.warning}</p>}
          {result.safer_prompt && (
            <>
              <p className="preview">{result.safer_prompt}</p>
              <button onClick={() => edit(result.safer_prompt)}>Use safer version</button>
            </>
          )}
        </section>
      )}
    </main>
  )
}
