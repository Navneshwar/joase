import { defineConfig } from '@playwright/test'

export const PORT = 14201, TOKEN = 'browser-test'

// JOASE_WEB: the folder of the finished website, with the browser version in app. That one brings its own backend.
const web = process.env.JOASE_WEB, folder = web ?? 'node_modules/.tmp/browser-test'

export default defineConfig({
  testDir: 'tests',
  globalSetup: web ? undefined : './tests/backend.ts',
  timeout: 120_000,
  // The update test changes a file of the finished website, so there only one test runs at a time.
  workers: web ? 1 : undefined,
  projects: (web ? ['chromium', 'firefox', 'webkit'] as const : ['chromium'] as const).map(name => ({ name, use: { browserName: name } })),
  use: { baseURL: `http://127.0.0.1:1420/${web ? 'app/' : ''}`, viewport: { width: 1440, height: 860 }, contextOptions: { reducedMotion: 'reduce' }, trace: 'retain-on-failure' },
  webServer: { command: `${web ? '' : `npx vite build --outDir ${folder} --emptyOutDir && `}npx vite preview --host 127.0.0.1 --port 1420 --strictPort --outDir ${folder}`, url: 'http://127.0.0.1:1420', env: { VITE_JOASE_PORT: String(PORT), VITE_JOASE_TOKEN: TOKEN } },
})
