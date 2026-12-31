const USE_MOCK = false // set to false when the backend is ready
const BASE = '' // Vite forwards /api to the backend

async function call(path, body) {
  const res = await fetch(BASE + path, body && {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`Server returned ${res.status}`)
  return res.json()
}

export const submitPrompt = async (body) => (USE_MOCK ? mockSubmit(body) : call('/api/submit', body))
export const getGraph = async () => (USE_MOCK ? structuredClone(graph) : call('/api/graph'))
export const getAlerts = async () => (USE_MOCK ? [...alerts] : call('/api/alerts'))

// Stand-in for the backend. It builds a real (simple) graph from what you type.
const ENTITY = /\[[A-Z]+_\d+\]|\b(?:January|February|March|April|June|July|August|September|October|November|December|hardware)\b/g
const graph = { nodes: [], edges: [] }
const alerts = []
const clues = []

function mockSubmit({ employee_id, masked_prompt, confirm }) {
  const found = [...new Set(masked_prompt.match(ENTITY) ?? [])]
  const events = []
  graph.nodes.forEach((n) => { n.isNew = false })
  graph.edges.forEach((e) => { e.isNew = false })
  for (const id of found) {
    if (graph.nodes.some((n) => n.id === id)) events.push(`Connects to earlier information: ${id}`)
    else {
      graph.nodes.push({ id, isNew: true })
      events.push(`New entity detected: ${id}`)
    }
  }
  found.forEach((a, i) => found.slice(i + 1).forEach((b) => {
    const known = graph.edges.some((e) => [e.source, e.target].includes(a) && [e.source, e.target].includes(b))
    if (known) return
    graph.edges.push({ source: a, target: b, isNew: true })
    events.push(`New relationship: ${a} → ${b}`)
  }))

  // Score only what is connected to this prompt, not the whole graph.
  const linked = new Set(found)
  for (let size = -1; size !== linked.size;) {
    size = linked.size
    graph.edges.forEach((e) => {
      if (linked.has(e.source) || linked.has(e.target)) linked.add(e.source).add(e.target)
    })
  }
  const risk_score = Math.min(Math.max(linked.size - 1, 0) * 35, 100)
  const decision = !found.length || risk_score < 50 ? 'allow' : risk_score < 80 ? 'warn' : 'block'
  const added = events.some((e) => e.startsWith('New'))
  const time = new Date().toISOString()
  if (added) clues.push({ ids: found, fact: `Mentioned ${found.join(', ')}`, employee_id, time })
  if (added && decision !== 'allow') {
    events.push('Potential sensitive combination detected')
    alerts.unshift({
      id: alerts.length + 1, time, risk_score, decision, clues: clues.filter((c) => c.ids.some((id) => linked.has(id))),
      inferred_secret: `Possible link between ${[...linked].join(', ')}`,
    })
  }
  const send = decision === 'allow' || (decision === 'warn' && confirm)
  return {
    decision, risk_score, events,
    warning: decision === 'allow' ? '' : 'Combined with earlier prompts, this could reveal a confidential plan.',
    safer_prompt: decision === 'allow' ? '' : masked_prompt.replace(ENTITY, '(detail removed)'),
    ai_response: send ? `(Simulated AI reply) Received: "${masked_prompt}"` : '',
  }
}