import { useEffect, useState } from 'react'
import { getAlerts } from './api'
import KnowledgeGraph from './KnowledgeGraph'
import './Dashboard.css'

const when = (t) => new Date(t).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })

export default function Dashboard() {
  const [alerts, setAlerts] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getAlerts().then(setAlerts).catch((e) => setError(e.message))
  }, [])

  return (
    <main>
      <KnowledgeGraph />
      <h1>Security alerts</h1>
      {error && <p role="alert">Couldn't load alerts ({error}). Reload to try again.</p>}
      {!alerts && !error && <p>Loading…</p>}
      {alerts?.length === 0 && <p>No alerts yet. Held prompts will appear here.</p>}
      {alerts?.map((a) => (
        <section key={a.id} className={a.decision}>
          <h2>{a.inferred_secret}</h2>
          <p>Risk score {a.risk_score} out of 100, {when(a.time)}</p>
          <ol className="trail">
            {a.clues.map((c, i) => (
              <li key={i} className={i === a.clues.length - 1 ? 'final' : ''}>
                <strong>{c.fact}</strong>
                <div>{c.employee_id}, {when(c.time)}</div>
                {i === a.clues.length - 1 && <div>This clue completed the picture.</div>}
              </li>
            ))}
          </ol>
        </section>
      ))}
    </main>
  )
}
