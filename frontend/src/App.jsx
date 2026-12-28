import { useEffect } from 'react'
import { BrowserRouter, Navigate, Outlet, Route, Routes } from 'react-router'
import SessionCheck from './components/SessionCheck.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import StatusPage from './pages/StatusPage.jsx'
import { useAuthStore } from './store/authStore.js'

function LoggedInOnly() {
  const status = useAuthStore((state) => state.status)
  if (status === 'logged-in') return <Outlet />
  if (status === 'logged-out') return <Navigate to="/login" replace />
  return <SessionCheck />
}

function LoggedOutOnly() {
  const status = useAuthStore((state) => state.status)
  if (status === 'logged-out') return <Outlet />
  if (status === 'logged-in') return <Navigate to="/" replace />
  return <SessionCheck />
}

export default function App() {
  const restoreSession = useAuthStore((state) => state.restoreSession)

  useEffect(() => {
    restoreSession()
  }, [restoreSession])

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<LoggedInOnly />}>
          <Route path="/" element={<HomePage />} />
        </Route>
        <Route element={<LoggedOutOnly />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>
        <Route path="/status" element={<StatusPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
