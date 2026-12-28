import { defineConfig } from '@playwright/test'

export const PORT = 14201, TOKEN = 'browser-test'

export default defineConfig({
  testDir: 'tests',
  globalSetup: './tests/backend.ts',
  timeout: 120_000,
  use: { baseURL: 'http://127.0.0.1:1420', viewport: { width: 1440, height: 860 }, trace: 'retain-on-failure' },
  webServer: { command: 'npm run dev', url: 'http://127.0.0.1:1420', env: { VITE_JOASE_PORT: String(PORT), VITE_JOASE_TOKEN: TOKEN } },
})
