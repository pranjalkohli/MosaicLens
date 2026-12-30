const USE_MOCK = true // set to false when Person 2's backend is ready
const BASE = 'http://localhost:8000'

export async function checkPrompt(body) {
  if (USE_MOCK) return mockCheck(body)
  const res = await fetch(`${BASE}/api/check`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`Server returned ${res.status}`)
  return res.json()
}

// Fake scoring so the UI can be built now: more distinct labels, more risk.
const seen = new Set()
function mockCheck({ masked_prompt }) {
  for (const label of masked_prompt.match(/\[[A-Z]+_\d+\]/g) ?? []) seen.add(label)
  const risk_score = Math.min(seen.size * 30, 100)
  const decision = risk_score >= 80 ? 'block' : risk_score >= 50 ? 'warn' : 'allow'
  return {
    decision,
    risk_score,
    warning: decision === 'allow' ? '' : 'Combined with earlier prompts, this could reveal a confidential plan.',
    safer_prompt: decision === 'allow' ? '' : masked_prompt.replace(/\[[A-Z]+_\d+\]/g, 'a partner'),
  }
}
