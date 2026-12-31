// Fictional demo names. Each always gets the same label, for every employee.
const KNOWN = {
  'Acme': '[SUPPLIER_1]',
  'Supplier Y': '[SUPPLIER_2]',
  'Project Orion': '[PROJECT_2]',
  'Project Kite': '[PROJECT_1]',
  'Nimbus Labs': '[COMPANY_1]',
}

const SECRETS = [
  [/\b(sk-[\w-]{8,}|AKIA[0-9A-Z]{16}|ghp_\w{20,}|tvly-[\w-]{8,})/g, '[KEY]'],
  [/\b(password|passwd|pwd)(\s*(?:is|=|:)\s*)\S+/gi, '$1$2[PASSWORD]'],
  [/[\w.+-]+@[\w-]+\.[\w.-]*\w/g, '[EMAIL]'],
]

export function mask(text) {
  let out = text
  for (const [pattern, label] of SECRETS) out = out.replace(pattern, label)
  for (const [name, label] of Object.entries(KNOWN)) {
    out = out.replace(new RegExp(`\\b${name}\\b`, 'gi'), label)
  }
  return out
}
