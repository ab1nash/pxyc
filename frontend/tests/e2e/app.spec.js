const { test, expect } = require('@playwright/test');

test.describe('Pxyc App - Basic Flows', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the app before each test
    await page.goto('/');
  });

  test('should load the app and display dashboard', async ({ page }) => {
    // Check that the app loads
    await expect(page).toHaveTitle(/Pxyc/);
    
    // Check that the main navigation is visible
    await expect(page.locator('text=Dashboard')).toBeVisible();
    await expect(page.locator('text=Patient Intake')).toBeVisible();
    await expect(page.locator('text=Schedule')).toBeVisible();
    await expect(page.locator('text=Session Coding')).toBeVisible();
    await expect(page.locator('text=Claims')).toBeVisible();
    
    // Check that dashboard content is displayed
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
    await expect(page.locator('text=Total Patients')).toBeVisible();
    await expect(page.locator('text=Expiring Pre-Auths')).toBeVisible();
  });

  test('should navigate between different pages', async ({ page }) => {
    // Test navigation to Patient Intake
    await page.click('text=Patient Intake');
    await expect(page.locator('h1:has-text("Patient Intake")')).toBeVisible();
    await expect(page.locator('text=Demographics')).toBeVisible();
    
    // Test navigation to Schedule
    await page.click('text=Schedule');
    await expect(page.locator('h1:has-text("Schedule")')).toBeVisible();
    
    // Test navigation to Session Coding
    await page.click('text=Session Coding');
    await expect(page.locator('h1:has-text("Session Coding")')).toBeVisible();
    
    // Test navigation to Claims
    await page.click('text=Claims');
    await expect(page.locator('h1:has-text("Claims")')).toBeVisible();
    
    // Test navigation back to Dashboard
    await page.click('text=Dashboard');
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
  });

  test('should have responsive navigation', async ({ page }) => {
    // Check that navigation items are clickable and have proper styling
    const navItems = ['Dashboard', 'Patient Intake', 'Schedule', 'Session Coding', 'Claims'];
    
    for (const item of navItems) {
      const navItem = page.locator(`text=${item}`);
      await expect(navItem).toBeVisible();
      await expect(navItem).toBeEnabled();
    }
  });

  test('should display app branding', async ({ page }) => {
    // Check that the app title is visible
    await expect(page.locator('text=Pxyc - Behavioral Health RCM')).toBeVisible();
  });
});
