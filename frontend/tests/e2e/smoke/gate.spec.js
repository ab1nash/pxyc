/**
 * Level 2 Gate Test - Smoke Tests Health Check
 * Quick smoke tests for critical functionality
 *
 * Checks:
 * - Critical paths work
 * - No major regressions
 * - Fast verification
 */
const { test, expect } = require('@playwright/test');

test.describe('Level 2 Gate - Smoke Tests', () => {
  test('should load dashboard quickly', async ({ page }) => {
    const startTime = Date.now();
    await page.goto('/');
    const loadTime = Date.now() - startTime;
    
    // Should load in reasonable time (less than 5 seconds)
    expect(loadTime).toBeLessThan(5000);
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
  });

  test('should handle patient intake smoke test', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Patient Intake');
    
    // Quick check that patient intake is functional
    await expect(page.locator('text=Demographics')).toBeVisible({ timeout: 3000 });
    await expect(page.locator('text=Insurance')).toBeVisible();
  });

  test('should handle claims smoke test', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Claims');
    
    // Quick check that claims page is functional
    await expect(page.locator('h1:has-text("Claims")')).toBeVisible({ timeout: 3000 });
  });

  test('should handle session coding smoke test', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Session Coding');
    
    // Quick check that session coding is functional
    await expect(page.locator('h1:has-text("Session Coding")')).toBeVisible({ timeout: 3000 });
  });
});

