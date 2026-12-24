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

// Throws ApiError for an error response, and fetch's own error when there is no response.
async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    signal: AbortSignal.timeout(TIMEOUT_MS),
    ...options,
  })
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(response.status, data)
  return data
}

export function getHealth() {
  return request('/health')
}
