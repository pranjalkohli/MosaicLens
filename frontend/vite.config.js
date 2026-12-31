
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  // Runs on your computer, not in the browser, so the keys stay private
  const env = loadEnv(mode, '../backend', '')
  const forward = (key) => ({
    target: 'http://127.0.0.1:8000',
    headers: { 'X-API-Key': key },
  })

  return {
    plugins: [react()],
    server: {
      proxy: {
        '/api/submit': forward(env.EMPLOYEE_API_KEY),
        '/api/alerts': forward(env.SECURITY_API_KEY),
        '/api/graph': forward(env.SECURITY_API_KEY),
      },
    },
  }
})
