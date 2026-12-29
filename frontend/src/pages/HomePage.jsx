import { useState } from 'react'
import { useAuthStore } from '../store/authStore.js'

export default function HomePage() {
  const user = useAuthStore((state) => state.user)
  const logout = useAuthStore((state) => state.logout)
  const [sending, setSending] = useState(false)

  function handleLogout() {
    setSending(true)
    logout()
  }

  return (
    <main className="page">
      <h1>Study Planner</h1>
      <section className="card">
        <h2>Welcome</h2>
        <p>
          Logged in as <strong className="break-word">{user.email}</strong>
        </p>
        <button type="button" onClick={handleLogout} disabled={sending}>
          {sending ? 'Logging out…' : 'Log out'}
        </button>
      </section>
    </main>
  )
}
