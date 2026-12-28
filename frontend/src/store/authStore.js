import { create } from 'zustand'
import * as api from '../services/api.js'

const TOKEN_KEY = 'study-planner-token'
const storedToken = localStorage.getItem(TOKEN_KEY)

// status: 'loading' | 'logged-in' | 'logged-out' | 'unreachable'
// notice: null | 'account-created' | 'logout-incomplete', shown on the login page
export const useAuthStore = create((set, get) => ({
  token: storedToken,
  user: null,
  status: storedToken ? 'loading' : 'logged-out',
  notice: null,

  // Checks the stored token and loads its user.
  restoreSession: async () => {
    if (!get().token) return
    set({ status: 'loading' })
    try {
      set({ user: await api.getMe(), status: 'logged-in' })
    } catch (error) {
      // A 401 has already logged the user out. For anything else, keep the token.
      if (error.status !== 401) set({ status: 'unreachable' })
    }
  },

  register: async (email, password) => {
    await api.register(email, password)
    set({ notice: 'account-created' })
  },

  login: async (email, password) => {
    const { access_token: token } = await api.login(email, password)
    localStorage.setItem(TOKEN_KEY, token)
    set({ token, notice: null })
    await get().restoreSession()
  },

  logout: async () => {
    const { token } = get()
    let notice = null
    try {
      await api.logout()
    } catch (error) {
      if (error.status !== 401) notice = 'logout-incomplete'
    }
    get().endSession(token)
    set({ notice })
  },

  // Forgets this token, unless a newer login has replaced it in the meantime.
  endSession: (token) => {
    if (localStorage.getItem(TOKEN_KEY) === token) localStorage.removeItem(TOKEN_KEY)
    if (get().token === token) set({ token: null, user: null, status: 'logged-out' })
  },
}))

api.connectSession({
  getToken: () => useAuthStore.getState().token,
  onUnauthorized: (token) => useAuthStore.getState().endSession(token),
})
