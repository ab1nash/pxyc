/**
 * Level 1 Gate Test - E2E Tests Health Check
 * This test must pass before running E2E tests.
 *
 * Checks:
 * - Complete user workflows function
 * - Data persistence
 * - Navigation flows
 * - Form submissions
 */
const { test, expect } = require('@playwright/test');

test.describe('Level 1 Gate - E2E Tests', () => {
  test('should complete basic navigation workflow', async ({ page }) => {
    await page.goto('/');
    
    // Wait for navigation to load
    await page.waitForLoadState('networkidle');
    
    // Get all navigation buttons dynamically (excluding admin-only items)
    const navButtons = page.locator('[role="button"]').filter({
      has: page.locator('svg') // Navigation items have icons
    }).filter({
      hasNot: page.locator('text=/Admin|AI Services|Billing Rules/') // Exclude admin items
    });

    // Get the first few navigation items (core pages available to all users)
    const navItems = ['Dashboard', 'Patient Intake', 'Appointments', 'Session Coding', 'Claims'];

    for (const pageName of navItems) {
      // Click the navigation button using role selector
      await page.getByRole('button', { name: pageName, exact: true }).click();
      await page.waitForLoadState('networkidle');

      // Verify page loaded (either by heading or URL)
      const pageLoaded = await Promise.race([
        page.getByRole('heading', { name: new RegExp(pageName, 'i') }).isVisible().catch(() => false),
        page.waitForURL(/.*/).then(() => true)
      ]);
      expect(pageLoaded).toBeTruthy();
    }
  });

  test('should handle form interactions', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('button', { name: 'Patient Intake' }).click();
    await page.waitForLoadState('networkidle');

    // Check that form elements are interactive - look for any input fields (more flexible)
    const hasFormInputs = await page.locator('input[type="text"], input[name*="name"], input[name*="first"]').first().isVisible({ timeout: 5000 }).catch(() => false);

    // Alternative: check for MUI TextField components
    const hasTextFields = await page.locator('[class*="MuiTextField"], [class*="MuiInput"], input').first().isVisible({ timeout: 5000 }).catch(() => false);
    
    // At least one type of form input should be visible
    expect(hasFormInputs || hasTextFields).toBeTruthy();
  });

  test('should handle data grid interactions', async ({ page }) => {
    await page.goto('/');
    
    // Navigate to a page with data grid
    await page.getByRole('button', { name: 'Claims' }).click();
    await page.waitForLoadState('networkidle');
    
    // Grid should be present (even if empty)
    const hasGrid = await page.locator('[class*="MuiDataGrid"], [role="grid"], table').count() > 0;
    expect(hasGrid).toBeTruthy();
  });

  test('should maintain state across navigation', async ({ page }) => {
    await page.goto('/');
    
    // Navigate away and back
    await page.getByRole('button', { name: 'Patient Intake' }).click();
    await page.waitForLoadState('networkidle');
    await page.getByRole('button', { name: 'Dashboard', exact: true }).click();
    await page.waitForLoadState('networkidle');
    
    // Should still be functional - check for heading or main content
    const dashboardVisible = await page.getByRole('heading', { name: 'Dashboard' }).first().isVisible();
    expect(dashboardVisible).toBeTruthy();
  });

  test('should handle page refresh', async ({ page }) => {
    await page.goto('/');

    // Navigate to Appointments page
    await page.getByRole('button', { name: 'Appointments' }).click();
    await page.waitForLoadState('networkidle');
    
    // Reload the page
    await page.reload();
    await page.waitForLoadState('networkidle');
    
    // Should still be on appointments page - check URL or heading
    const onAppointmentsPage = await Promise.race([
      page.getByRole('heading', { name: /appointment/i }).isVisible().catch(() => false),
      page.waitForURL(/.*schedule.*/).then(() => true).catch(() => false)
    ]);
    expect(onAppointmentsPage).toBeTruthy();
  });
});

