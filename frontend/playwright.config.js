// @ts-check
const { defineConfig, devices } = require('@playwright/test');

/**
 * Hierarchical Test Configuration with Gate Tests
 * 
 * Test Hierarchy:
 * - Level 0: Root gate test (tests/gate.spec.js)
 * - Level 1: Category gates (tests/e2e/gate.spec.js)
 * - Level 2: Feature-specific gates (tests/e2e/smoke/gate.spec.js)
 * 
 * @see https://playwright.dev/docs/test-configuration
 */
module.exports = defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', { outputFolder: 'playwright-report' }],
    ['json', { outputFile: 'test-results.json' }],
    ['list']
  ],

  use: {
    baseURL: process.env.REACT_APP_FRONTEND_URL || `http://localhost:${process.env.REACT_APP_FRONTEND_PORT || 3001}`,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },

  projects: [
    // Setup authentication once before all tests
    {
      name: 'setup',
      testMatch: /.*\.setup\.js/,
    },
    // Gate tests - run these first
    {
      name: 'gate-l0',
      testMatch: /tests\/gate\.spec\.js/,
      dependencies: ['setup'],
      use: {
        ...devices['Desktop Chrome'],
        storageState: '.auth/user.json',
      },
    },
    {
      name: 'gate-l1-e2e',
      testMatch: /tests\/e2e\/gate\.spec\.js/,
      dependencies: ['gate-l0'],
      use: {
        ...devices['Desktop Chrome'],
        storageState: '.auth/user.json',
      },
    },
    {
      name: 'gate-l2-smoke',
      testMatch: /tests\/e2e\/smoke\/gate\.spec\.js/,
      dependencies: ['gate-l1-e2e'],
      use: {
        ...devices['Desktop Chrome'],
        storageState: '.auth/user.json',
      },
    },

    // Main test suites - run after gates pass
    {
      name: 'chromium',
      dependencies: ['gate-l0'],
      testIgnore: /gate\.spec\.js/,
      use: {
        ...devices['Desktop Chrome'],
        storageState: '.auth/user.json',
      },
    },
    {
      name: 'firefox',
      dependencies: ['gate-l0'],
      testIgnore: /gate\.spec\.js/,
      use: {
        ...devices['Desktop Firefox'],
        storageState: '.auth/user.json',
      },
    },
    {
      name: 'webkit',
      dependencies: ['gate-l0'],
      testIgnore: /gate\.spec\.js/,
      use: {
        ...devices['Desktop Safari'],
        storageState: '.auth/user.json',
      },
    },

    // Mobile testing - optional
    {
      name: 'mobile-chrome',
      dependencies: ['gate-l0'],
      testIgnore: /gate\.spec\.js/,
      use: {
        ...devices['Pixel 5'],
        storageState: '.auth/user.json',
      },
    },
    {
      name: 'mobile-safari',
      dependencies: ['gate-l0'],
      testIgnore: /gate\.spec\.js/,
      use: {
        ...devices['iPhone 12'],
        storageState: '.auth/user.json',
      },
    },
  ],

  webServer: {
    command: `BROWSER=none PORT=${process.env.PORT || process.env.REACT_APP_FRONTEND_PORT || 3001} npm start`,
    url: process.env.REACT_APP_FRONTEND_URL || `http://localhost:${process.env.REACT_APP_FRONTEND_PORT || 3001}`,
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
    stdout: 'pipe',
    stderr: 'pipe',
    env: {
      REACT_APP_BACKEND_URL: process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001',
      REACT_APP_BACKEND_PORT: process.env.REACT_APP_BACKEND_PORT || '8001',
    },
  },
});
