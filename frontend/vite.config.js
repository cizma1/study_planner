import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  // The backend's CORS_ORIGINS lists this port, so fail instead of picking another.
  server: { port: 5173, strictPort: true },
})
