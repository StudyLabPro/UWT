import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tsconfigPaths from 'vite-tsconfig-paths'

export default defineConfig(({ command, mode }) => ({
  build: {
    sourcemap: false,
  },
  plugins: [
    react(command === 'serve' && mode === 'development'
      ? { babel: { plugins: ['react-dev-locator'] } }
      : {}),
    tsconfigPaths(),
  ],
}))
