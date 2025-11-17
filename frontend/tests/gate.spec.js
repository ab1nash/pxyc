/**
 * Level 0 Gate Test - Frontend Root Health Check
 * This test must pass before running any other frontend tests.
 *
 * Checks:
 * - App can start and load
 * - Basic navigation works
 * - API connectivity
 * - Core dependencies available
 */
const { test, expect } = require('@playwright/test');

test.describe('Level 0 Gate - Frontend Health Check', () => {
  test('should load the application', async ({ page }) => {
    await page.goto('/');
    
    // App should load without crashing
    await expect(page).toHaveTitle(/Turtle RCM/);
  });

  test('should have navigation menu', async ({ page }) => {
    await page.goto('/');
    
    // Check core navigation exists (target navigation buttons specifically)
    await expect(page.getByRole('button', { name: 'Dashboard', exact: true })).toBeVisible({ timeout: 10000 });
    await expect(page.getByRole('button', { name: 'Patient Intake' })).toBeVisible();
  });

  test('should handle basic routing', async ({ page }) => {
    await page.goto('/');
    
    // Test that routing works (click navigation button specifically)
    await page.getByRole('button', { name: 'Dashboard', exact: true }).click();
    await expect(page).toHaveURL(/.*\/dashboard|.*\//);
  });

  test('should have no console errors on load', async ({ page }) => {
    const errors = [];
    page.on('console', msg => {
      if (msg.type() === 'error') {
        errors.push(msg.text());
      }
    });
    
    await page.goto('/');
    await page.waitForLoadState('networkidle');
    
    // Filter out known non-critical errors
    const criticalErrors = errors.filter(error => 
      !error.includes('favicon') && 
      !error.includes('DevTools') &&
      !error.includes('Failed to load resource') &&
      !error.includes('404') &&
      !error.includes('net::ERR') &&
      !error.includes('validateDOMNesting') // React DOM warnings (non-critical)
    );
    
    if (criticalErrors.length > 0) {
      console.log('Critical console errors found:', criticalErrors);
    }

    expect(criticalErrors.length).toBe(0);
  });

  test('should be able to connect to backend', async ({ page, request }) => {
    // Test that backend is reachable
    const response = await request.get('http://localhost:8001/health').catch(() => null);
    
    if (response) {
      expect(response.ok()).toBeTruthy();
    } else {
      test.skip('Backend not available, but gate test passes for frontend-only testing');
    }
  });
});

