import { useState } from 'react'
import { Link } from 'react-router'
import FormField from '../components/FormField.jsx'
import { getFormErrors } from '../formErrors.js'
import { useAuthStore } from '../store/authStore.js'

const NOTICES = {
  'account-created': { className: 'success', text: 'Account created. Log in to continue.' },
  'logout-incomplete': {
    className: 'error',
    text: 'You are logged out here, but the server could not be reached. Other devices may still be logged in.',
  },
}

export default function LoginPage() {
  const login = useAuthStore((state) => state.login)
  const notice = NOTICES[useAuthStore((state) => state.notice)]
  const [errors, setErrors] = useState({})
  const [sending, setSending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setErrors({})
    setSending(true)
    try {
      await login(form.get('email'), form.get('password'))
    } catch (error) {
      setErrors(getFormErrors(error))
      setSending(false)
    }
  }

  return (
    <main className="page">
      <h1>Study Planner</h1>
      <form className="card" onSubmit={handleSubmit}>
        <h2>Log in</h2>
        {notice && (
          <p className={notice.className} role="status">
            {notice.text}
          </p>
        )}
        <FormField id="email" label="Email" type="email" autoComplete="username" required error={errors.email} />
        <FormField
          id="password"
          label="Password"
          type="password"
          autoComplete="current-password"
          required
          error={errors.password}
        />
        {errors.form && (
          <p className="error" role="alert">
            {errors.form}
          </p>
        )}
        <button type="submit" disabled={sending}>
          {sending ? 'Logging in…' : 'Log in'}
        </button>
      </form>
      <p className="page-link">
        No account yet? <Link to="/register">Register</Link>
      </p>
      <p className="page-link">
        <Link to="/status">System status</Link>
      </p>
    </main>
  )
}
