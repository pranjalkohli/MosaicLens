import { useEffect, useState } from 'react'
import { getGraph } from './api'

export default function KnowledgeGraph() {
  const [graph, setGraph] = useState({ nodes: [], edges: [] })
  const [error, setError] = useState('')

  useEffect(() => {
    const load = () => getGraph()
      .then((g) => { setGraph(g); setError('') })
      .catch((e) => setError(e.message))
    load()
    const timer = setInterval(load, 3000)
    return () => clearInterval(timer)
  }, [])

  const at = {}
  graph.nodes.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / graph.nodes.length
    at[n.id] = [300 + 180 * Math.cos(angle), 180 + 130 * Math.sin(angle)]
  })

  return (
    <>
      <h2>Knowledge graph</h2>
      {error && <p role="alert">Couldn't load the graph ({error}).</p>}
      {!graph.nodes.length ? <p>Send a prompt to start the graph.</p> : (
        <svg className="graph" viewBox="0 0 600 360" role="img" aria-label="Connections between detected entities">
          {graph.edges.map((e) => at[e.source] && at[e.target] && (
            <line key={e.source + e.target} className={e.isNew ? 'new' : ''}
              x1={at[e.source][0]} y1={at[e.source][1]} x2={at[e.target][0]} y2={at[e.target][1]} />
          ))}
          {graph.nodes.map((n) => (
            <g key={n.id} className={n.isNew ? 'new' : ''}>
              <circle cx={at[n.id][0]} cy={at[n.id][1]} r="10" />
              <text x={at[n.id][0]} y={at[n.id][1] + 26} textAnchor="middle">{n.id}</text>
            </g>
          ))}
        </svg>
      )}
      {graph.edges.length > 0 && (
        <details>
          <summary>Accumulated connections ({graph.edges.length})</summary>
          <ul>{graph.edges.map((e) => <li key={e.source + e.target}>{e.source} and {e.target}</li>)}</ul>
        </details>
      )}
    </>
  )
}
