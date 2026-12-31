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

export async function getAlerts() {
  if (USE_MOCK) return MOCK_ALERTS
  const res = await fetch(`${BASE}/api/alerts`)
  if (!res.ok) throw new Error(`Server returned ${res.status}`)
  return res.json()
}

// Sample data only, fictional.
const MOCK_ALERTS = [
  {
    id: 1, time: '2026-12-30T11:20:00', risk_score: 90, decision: 'block',
    inferred_secret: '[COMPANY_1] is switching to [SUPPLIER_1] for an unannounced launch',
    clues: [
      { fact: '[SUPPLIER_1] was asked for a sample shipment', employee_id: 'emp-04', time: '2026-12-22T09:10:00' },
      { fact: '[PROJECT_1] has a launch date in March', employee_id: 'emp-02', time: '2026-12-27T15:40:00' },
      { fact: '[PROJECT_1] needs parts from [SUPPLIER_1]', employee_id: 'emp-01', time: '2026-12-30T11:20:00' },
    ],
  },
]
