// Phase 4 gates run in a real Chromium. TARGET: BASE_URL (a running app) or the bundled fixtures.
const { defineConfig } = require('@playwright/test');

const external = process.env.BASE_URL;

module.exports = defineConfig({
  testDir: './tests',
  testMatch: '**/*.spec.js',
  fullyParallel: true,
  reporter: 'list',
  use: { baseURL: external || 'http://127.0.0.1:4173', browserName: 'chromium' },
  webServer: external
    ? undefined
    : {
        command: 'python3 -m http.server 4173 --bind 127.0.0.1 --directory tests/fixtures/browser',
        url: 'http://127.0.0.1:4173/good/index.html',
        reuseExistingServer: !process.env.CI,
      },
});
