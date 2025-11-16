# Frontend Testing Guide

This document provides comprehensive information about testing the Turtle RCM frontend application.

## Overview

The frontend uses multiple testing approaches:

1. **Unit Tests** - React Testing Library (existing)
2. **End-to-End Tests** - Playwright (new)
3. **Integration Tests** - Playwright (new)

## E2E Testing with Playwright

### Prerequisites

- **Node.js 18+** (Playwright requires Node 18 or higher)
- **Modern browser** (Chrome, Firefox, Safari)
- **Frontend app running** on the configured port (default: `http://localhost:3001`)
- **Environment variables** configured (see `env.example`)

### Quick Start

```bash
# Check Node.js version
node -v  # Should be 18+

# Copy environment variables
cp env.example .env

# Install dependencies
npm install

# Start the app (uses REACT_APP_FRONTEND_PORT from .env)
npm start

# In another terminal, run tests
npm run test:e2e:run
```

### Test Commands

| Command | Description |
|---------|-------------|
| `npm run test:e2e` | Run all E2E tests (headless) |
| `npm run test:e2e:ui` | Run tests with interactive UI |
| `npm run test:e2e:headed` | Run tests with visible browser |
| `npm run test:e2e:debug` | Run tests in debug mode |
| `npm run test:e2e:report` | View test report |
| `npm run test:e2e:run` | Smart test runner (handles Node version) |
| `npm run test:e2e:docker` | Run tests in Docker container |

### Test Structure

```
tests/e2e/
├── app.spec.js              # Basic app functionality
├── dashboard.spec.js        # Dashboard features
├── patient-intake.spec.js   # Patient intake flow
├── navigation.spec.js       # Navigation and routing
├── integration.spec.js      # End-to-end workflows
└── helpers/
    └── test-helpers.js      # Reusable utilities
```

### Test Categories

#### 1. App Flow Tests (`app.spec.js`)
- ✅ App loading and initialization
- ✅ Navigation between pages
- ✅ Responsive design
- ✅ App branding

#### 2. Dashboard Tests (`dashboard.spec.js`)
- ✅ Statistics display
- ✅ Recent patients section
- ✅ Alerts and notifications
- ✅ Responsive layout

#### 3. Patient Intake Tests (`patient-intake.spec.js`)
- ✅ Multi-step form navigation
- ✅ Form validation
- ✅ Data input and submission
- ✅ Pre-authorization management

#### 4. Navigation Tests (`navigation.spec.js`)
- ✅ Menu navigation
- ✅ Active state highlighting
- ✅ Browser back/forward
- ✅ Accessibility

#### 5. Integration Tests (`integration.spec.js`)
- ✅ Complete user workflows
- ✅ Cross-page functionality
- ✅ Error handling
- ✅ Performance testing

## Running Tests

### Option 1: Direct Playwright (Node 18+)

```bash
# Start the app
npm start

# Run tests
npm run test:e2e
```

### Option 2: Smart Test Runner

```bash
# Handles Node version check and app startup
npm run test:e2e:run

# With options
npm run test:e2e:run --headed    # Visible browser
npm run test:e2e:run --ui        # Interactive UI
npm run test:e2e:run --debug     # Debug mode
```

### Option 3: Docker (Any Node Version)

```bash
# Run tests in Docker container
npm run test:e2e:docker
```

## Environment Variables

The testing setup uses environment variables for port configuration:

### Required Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `REACT_APP_FRONTEND_PORT` | Frontend port number | `3001` |
| `REACT_APP_BACKEND_PORT` | Backend port number | `8001` |
| `REACT_APP_FRONTEND_URL` | Complete frontend URL | `http://localhost:3001` |
| `REACT_APP_BACKEND_URL` | Complete backend URL | `http://localhost:8001` |

### Setup

```bash
# Copy the example environment file
cp env.example .env

# Edit .env to customize ports if needed
# REACT_APP_FRONTEND_PORT=3001
# REACT_APP_BACKEND_PORT=8001
```

## Test Configuration

### Playwright Config (`playwright.config.js`)

- **Browsers**: Chrome, Firefox, Safari, Mobile Chrome, Mobile Safari
- **Base URL**: Uses `REACT_APP_FRONTEND_URL` or `http://localhost:${REACT_APP_FRONTEND_PORT}`
- **Auto-start**: Development server starts automatically
- **Retries**: 2 retries on CI, 0 locally
- **Parallel**: Tests run in parallel for speed
- **Environment**: Respects port configuration from environment variables

### Test Helpers (`helpers/test-helpers.js`)

Reusable functions for common test operations:

```javascript
// Fill out patient demographics
await fillDemographicsForm(page, {
  firstName: 'John',
  lastName: 'Doe',
  // ... other fields
});

// Complete entire patient intake flow
await completePatientIntakeFlow(page, {
  demographicsData: { /* ... */ },
  insuranceData: { /* ... */ }
});

// Navigate to specific page
await navigateToPage(page, 'Dashboard');

// Wait for app to load
await waitForAppLoad(page);

// Get configured URLs
const frontendUrl = getFrontendUrl(); // Uses REACT_APP_FRONTEND_URL
const backendUrl = getBackendUrl();   // Uses REACT_APP_BACKEND_URL
```

## Writing New Tests

### 1. Create Test File

```javascript
// tests/e2e/my-feature.spec.js
const { test, expect } = require('@playwright/test');

test.describe('My Feature', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should do something', async ({ page }) => {
    // Test implementation
    await expect(page.locator('selector')).toBeVisible();
  });
});
```

### 2. Use Test Helpers

```javascript
const { navigateToPage, fillDemographicsForm } = require('./helpers/test-helpers');

test('should complete patient intake', async ({ page }) => {
  await navigateToPage(page, 'Patient Intake');
  await fillDemographicsForm(page, { firstName: 'Jane' });
  // ... rest of test
});
```

### 3. Follow Best Practices

- Use descriptive test names
- Group related tests with `test.describe()`
- Use `test.beforeEach()` for setup
- Use page object model for complex pages
- Take screenshots for debugging

## Debugging Tests

### Debug Mode
```bash
npm run test:e2e:debug
```

### Screenshots
Tests automatically take screenshots on failure in `test-results/`

### Videos
Videos are recorded in headed mode in `test-results/`

### Traces
Use `trace: 'on-first-retry'` for detailed debugging

## CI/CD Integration

### GitHub Actions
Tests run automatically on:
- Push to `main` or `develop` branches
- Pull requests to `main` branch
- Changes to `frontend/` directory

### Test Artifacts
- Test reports uploaded as artifacts
- Screenshots and videos on failure
- 30-day retention for reports
- 7-day retention for videos

## Troubleshooting

### Common Issues

#### Node.js Version
```bash
# Check version
node -v

# Update to Node 18+ using nvm
nvm install 18
nvm use 18

# Or use Docker
npm run test:e2e:docker
```

#### Port Conflicts
```bash
# Check if port 3001 is in use
lsof -i :3001

# Kill process if needed
kill -9 <PID>
```

#### Browser Installation
```bash
# Install Playwright browsers
npx playwright install

# Check installation
npx playwright install --dry-run
```

#### App Not Starting
```bash
# Check for errors
npm start

# Clear cache
rm -rf node_modules package-lock.json
npm install
```

### Debug Commands

```bash
# Run specific test file
npx playwright test tests/e2e/app.spec.js

# Run tests in specific browser
npx playwright test --project=chromium

# Run tests with specific pattern
npx playwright test --grep "dashboard"

# Generate test code
npx playwright codegen localhost:3001
```

## Performance

### Test Execution Time
- **Local**: ~2-3 minutes for full suite
- **CI**: ~5-7 minutes (includes setup)
- **Parallel**: Tests run in parallel for speed

### Optimization Tips
- Use `page.waitForLoadState('networkidle')` for stability
- Use `test.beforeEach()` for common setup
- Use test helpers to reduce duplication
- Run specific test files during development

## Best Practices

### Test Organization
- One test file per feature/page
- Group related tests with `test.describe()`
- Use descriptive test names
- Keep tests independent

### Test Data
- Use test helpers for common data
- Use realistic but fake data
- Clean up data between tests
- Use constants for repeated values

### Assertions
- Use specific selectors
- Wait for elements to be visible
- Test both positive and negative cases
- Verify user-visible behavior

### Maintenance
- Update tests when UI changes
- Remove obsolete tests
- Keep test helpers up to date
- Monitor test performance

## Resources

- [Playwright Documentation](https://playwright.dev/)
- [Test Helpers](./tests/e2e/helpers/test-helpers.js)
- [Test Configuration](./playwright.config.js)
- [GitHub Actions Workflow](../.github/workflows/e2e-tests.yml)
