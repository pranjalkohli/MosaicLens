import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import Dashboard from './Dashboard.jsx'
import './index.css'

function Root() {
  const [page, setPage] = useState('check')
  return (
    <>
      <nav>
        <button aria-pressed={page === 'check'} onClick={() => setPage('check')}>Check a prompt</button>
        <button aria-pressed={page === 'alerts'} onClick={() => setPage('alerts')}>Security alerts</button>
      </nav>
      <div hidden={page !== 'check'}><App /></div>
      {page === 'alerts' && <Dashboard />}
    </>
  )
}

createRoot(document.getElementById('root')).render(<Root />)
