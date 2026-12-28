const BASE_URL = import.meta.env.VITE_API_URL
const TIMEOUT_MS = 10_000

export class ApiError extends Error {
  constructor(status, data) {
    super(`Request failed with status ${status}`)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

// The auth store connects itself here, so this file does not depend on it.
let session = { getToken: () => null, onUnauthorized: () => {} }

export function connectSession(newSession) {
  session = newSession
}

// Throws ApiError for an error response, and fetch's own error when there is no response.
async function request(path, { method = 'GET', body } = {}) {
  const token = session.getToken()
  const headers = {}
  if (token) headers.Authorization = `Bearer ${token}`
  if (body) headers['Content-Type'] = 'application/json'

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body && JSON.stringify(body),
    signal: AbortSignal.timeout(TIMEOUT_MS),
  })
  const data = await response.json().catch(() => null)
  if (response.status === 401 && token) session.onUnauthorized(token)
  if (!response.ok) throw new ApiError(response.status, data)
  return data
}

export function getHealth() {
  return request('/health')
}

export function register(email, password) {
  return request('/auth/register', { method: 'POST', body: { email, password } })
}

export function login(email, password) {
  return request('/auth/login', { method: 'POST', body: { email, password } })
}

export function logout() {
  return request('/auth/logout', { method: 'POST' })
}

export function getMe() {
  return request('/auth/me')
}
