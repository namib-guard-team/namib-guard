import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  use: {
    baseURL: 'http://127.0.0.1:52753',
    channel: process.env.PW_CHANNEL,
  },
  webServer: {
    command: 'npm run preview -- --host 127.0.0.1 --port 52753 --strictPort',
    url: 'http://127.0.0.1:52753',
    timeout: 60_000,
  },
})
