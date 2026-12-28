import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import FormField from '../components/FormField.jsx'
import PasswordRules from '../components/PasswordRules.jsx'
import { getFormErrors } from '../formErrors.js'
import { useAuthStore } from '../store/authStore.js'

export default function RegisterPage() {
  const register = useAuthStore((state) => state.register)
  const navigate = useNavigate()
  const [errors, setErrors] = useState({})
  const [sending, setSending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setErrors({})
    setSending(true)
    try {
      await register(form.get('email'), form.get('password'))
      navigate('/login')
    } catch (error) {
      setErrors(getFormErrors(error))
      setSending(false)
    }
  }

  return (
    <main className="page">
      <h1>Study Planner</h1>
      <form className="card" onSubmit={handleSubmit}>
        <h2>Create an account</h2>
        <FormField id="email" label="Email" type="email" autoComplete="username" required error={errors.email} />
        <FormField
          id="password"
          label="Password"
          type="password"
          autoComplete="new-password"
          required
          error={errors.password}
          describedBy="password-rules"
        />
        <PasswordRules id="password-rules" failedCodes={errors.failedRules ?? []} />
        {errors.form && (
          <p className="error" role="alert">
            {errors.form}
          </p>
        )}
        <button type="submit" disabled={sending}>
          {sending ? 'Creating account…' : 'Register'}
        </button>
      </form>
      <p className="page-link">
        Already have an account? <Link to="/login">Log in</Link>
      </p>
    </main>
  )
}
