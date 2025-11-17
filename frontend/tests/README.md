# E2E Testing with Playwright

This directory contains end-to-end tests for the Turtle RCM frontend application using Playwright.

## Prerequisites

- Node.js 18 or higher (Playwright requires Node 18+)
- The frontend application should be running on `http://localhost:3001`
- The backend should be running with the default admin user (username: `admin`, password: `admin123`)

## Authentication

Tests are automatically authenticated using a setup script (`auth.setup.js`) that runs before all tests:
- Logs in with default admin credentials (`admin` / `admin123`)
- Saves the authentication state to `.auth/user.json`
- All tests reuse this authenticated state

If you need to test with different credentials or test login functionality specifically, use the `login()` helper from `test-helpers.js`.

## Test Structure

```
tests/
├── auth.setup.js                # Authentication setup (runs first)
├── gate.spec.js                 # Level 0 gate tests
├── e2e/
│   ├── gate.spec.js             # Level 1 gate tests
│   ├── app.spec.js              # Basic app functionality tests
│   ├── dashboard.spec.js        # Dashboard-specific tests
│   ├── patient-intake.spec.js   # Patient intake flow tests
│   ├── navigation.spec.js       # Navigation and routing tests
│   ├── integration.spec.js      # End-to-end integration tests
│   ├── smoke/
│   │   └── gate.spec.js         # Level 2 gate tests
│   └── helpers/
│       └── test-helpers.js      # Reusable test utilities
└── README.md                    # This file
```

## Running Tests

### All Tests
```bash
npm run test:e2e
```

### Interactive UI Mode
```bash
npm run test:e2e:ui
```

### Headed Mode (see browser)
```bash
npm run test:e2e:headed
```

### Debug Mode
```bash
npm run test:e2e:debug
```

### View Test Report
```bash
npm run test:e2e:report
```

## Test Categories

### 1. App Flow Tests (`app.spec.js`)
- Basic app loading and initialization
- Navigation between pages
- Responsive design checks
- App branding verification

### 2. Dashboard Tests (`dashboard.spec.js`)
- Dashboard statistics display
- Recent patients section
- Alerts and notifications
- Responsive layout verification

### 3. Patient Intake Tests (`patient-intake.spec.js`)
- Multi-step form navigation
- Form validation
- Data input and submission
- Pre-authorization management

### 4. Navigation Tests (`navigation.spec.js`)
- Menu navigation
- Active state highlighting
- Browser back/forward support
- Accessibility features

### 5. Integration Tests (`integration.spec.js`)
- Complete user workflows
- Cross-page functionality
- Error handling
- Performance testing

## Test Helpers

The `helpers/test-helpers.js` file contains reusable functions:

- `login()` - Manually login with custom credentials (optional)
- `fillDemographicsForm()` - Fill out patient demographics
- `fillInsuranceForm()` - Fill out insurance information
- `completePatientIntakeFlow()` - Complete entire intake process
- `navigateToPage()` - Navigate to specific pages
- `waitForAppLoad()` - Wait for app to fully load
- `takeDebugScreenshot()` - Take screenshots for debugging

## Configuration

Tests are configured in `playwright.config.js`:

- **Browsers**: Chrome, Firefox, Safari, Mobile Chrome, Mobile Safari
- **Base URL**: `http://localhost:3001`
- **Auto-start**: Development server starts automatically
- **Retries**: 2 retries on CI, 0 locally
- **Parallel**: Tests run in parallel for speed

## Writing New Tests

1. Create a new `.spec.js` file in the `tests/e2e/` directory
2. Import Playwright test functions: `const { test, expect } = require('@playwright/test');`
3. Use the test helpers from `helpers/test-helpers.js` for common operations
4. Follow the existing patterns for consistency

### Example Test Structure

```javascript
const { test, expect } = require('@playwright/test');

test.describe('Feature Name', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should do something', async ({ page }) => {
    // Test implementation
    await expect(page.locator('selector')).toBeVisible();
  });
});
```

## Debugging Tests

1. **Debug Mode**: Use `npm run test:e2e:debug` to step through tests
2. **Screenshots**: Tests automatically take screenshots on failure
3. **Video**: Tests record videos in headed mode
4. **Traces**: Use `trace: 'on-first-retry'` for detailed debugging

## CI/CD Integration

The tests are configured to run in CI environments:

- Tests run in headless mode
- Screenshots and videos are captured on failure
- HTML reports are generated
- Tests retry twice on failure

## Troubleshooting

### Common Issues

1. **Node.js Version**: Ensure Node.js 18+ is installed
2. **Port Conflicts**: Make sure port 3001 is available
3. **Browser Installation**: Run `npx playwright install` if browsers aren't installed
4. **Timeout Issues**: Increase timeout in `playwright.config.js` if needed

### Debug Commands

```bash
# Install browsers
npx playwright install

# Check browser installation
npx playwright install --dry-run

# Run specific test file
npx playwright test tests/e2e/app.spec.js

# Run tests in specific browser
npx playwright test --project=chromium
```
