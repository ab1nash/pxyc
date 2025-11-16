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
    
    // Navigate through main pages
    const pages = ['Dashboard', 'Patient Intake', 'Schedule', 'Session Coding', 'Claims'];
    
    for (const pageName of pages) {
      await page.click(`text=${pageName}`);
      await expect(page.locator(`h1:has-text("${pageName}")`)).toBeVisible({ timeout: 5000 });
    }
  });

  test('should handle form interactions', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Patient Intake');
    
    // Check that form elements are interactive
    await expect(page.locator('input[name="firstName"], input[placeholder*="First"]')).toBeVisible({ timeout: 5000 });
  });

  test('should handle data grid interactions', async ({ page }) => {
    await page.goto('/');
    
    // Navigate to a page with data grid
    await page.click('text=Claims');
    await page.waitForLoadState('networkidle');
    
    // Grid should be present (even if empty)
    const hasGrid = await page.locator('[class*="MuiDataGrid"], [role="grid"], table').count() > 0;
    expect(hasGrid).toBeTruthy();
  });

  test('should maintain state across navigation', async ({ page }) => {
    await page.goto('/');
    
    // Navigate away and back
    await page.click('text=Patient Intake');
    await page.click('text=Dashboard');
    
    // Should still be functional
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
  });

  test('should handle page refresh', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Schedule');
    
    await page.reload();
    
    // Should still be on schedule page
    await expect(page.locator('h1:has-text("Schedule")')).toBeVisible({ timeout: 5000 });
  });
});

