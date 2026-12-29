import { useEffect } from 'react'
import { Link } from 'react-router'
import { useHealthStore } from '../store/healthStore.js'

const MESSAGES = {
  loading: { className: 'muted', text: 'Checking the backend…' },
  healthy: { className: 'success', text: 'The backend and database are working.' },
  'database-down': {
    className: 'error',
    text: 'The backend is working, but the database is unavailable.',
  },
  unreachable: { className: 'error', text: 'The backend cannot be reached.' },
}

export default function StatusPage() {
  const status = useHealthStore((state) => state.status)
  const loadHealth = useHealthStore((state) => state.loadHealth)

  useEffect(() => {
    loadHealth()
  }, [loadHealth])

  const { className, text } = MESSAGES[status]
  const failed = status === 'database-down' || status === 'unreachable'

  return (
    <main className="page">
      <h1>Study Planner</h1>
      <section className="card">
        <h2>System status</h2>
        <p className={className} role="status">
          {text}
        </p>
        {failed && (
          <button type="button" onClick={loadHealth}>
            Try again
          </button>
        )}
      </section>
      <p className="page-link">
        <Link to="/">Back to the app</Link>
      </p>
    </main>
  )
}
