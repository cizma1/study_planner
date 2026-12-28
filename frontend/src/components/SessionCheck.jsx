import { Link } from 'react-router'
import { useAuthStore } from '../store/authStore.js'

// Shown while a stored login is being checked, or when it could not be checked.
export default function SessionCheck() {
  const status = useAuthStore((state) => state.status)
  const restoreSession = useAuthStore((state) => state.restoreSession)

  return (
    <main className="page">
      <h1>Study Planner</h1>
      <section className="card">
        {status === 'loading' ? (
          <p className="muted" role="status">
            Loading…
          </p>
        ) : (
          <>
            <p className="error" role="alert">
              The server cannot be reached. You are still logged in on this device.
            </p>
            <button type="button" onClick={restoreSession}>
              Try again
            </button>
          </>
        )}
      </section>
      <p className="page-link">
        <Link to="/status">System status</Link>
      </p>
    </main>
  )
}
