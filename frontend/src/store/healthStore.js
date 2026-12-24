import { create } from 'zustand'
import { getHealth } from '../services/api.js'

// status: 'loading' | 'healthy' | 'database-down' | 'unreachable'
export const useHealthStore = create((set) => ({
  status: 'loading',

  loadHealth: async () => {
    set({ status: 'loading' })
    try {
      const health = await getHealth()
      set({ status: health?.status === 'ok' ? 'healthy' : 'unreachable' })
    } catch (error) {
      const databaseDown = error.status === 503 && error.data?.database === 'unavailable'
      set({ status: databaseDown ? 'database-down' : 'unreachable' })
    }
  },
}))
