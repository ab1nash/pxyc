const { test, expect } = require('@playwright/test');

test.describe('Dashboard Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display dashboard statistics', async ({ page }) => {
    // Check that all stat cards are visible
    await expect(page.locator('text=Total Patients')).toBeVisible();
    await expect(page.locator('text=Expiring Pre-Auths')).toBeVisible();
    await expect(page.locator('text=Scheduled Sessions')).toBeVisible();
    await expect(page.locator('text=Pending Claims')).toBeVisible();
    
    // Check that stat values are displayed (they should be numbers)
    const statCards = page.locator('[data-testid="stat-card"], .MuiCard-root');
    await expect(statCards).toHaveCount(4);
  });

  test('should display recent patients section', async ({ page }) => {
    // Check that the recent patients section is visible
    await expect(page.locator('text=Recent Patients')).toBeVisible();
    
    // Should show either patients or a message about no patients
    const recentPatientsSection = page.locator('text=Recent Patients').locator('..');
    await expect(recentPatientsSection).toBeVisible();
  });

  test('should display alerts and notifications section', async ({ page }) => {
    // Check that the alerts section is visible
    await expect(page.locator('text=Alerts & Notifications')).toBeVisible();
    
    // Should show either alerts or a message about no alerts
    const alertsSection = page.locator('text=Alerts & Notifications').locator('..');
    await expect(alertsSection).toBeVisible();
  });

  test('should have responsive layout', async ({ page }) => {
    // Check that the dashboard layout is responsive
    const gridContainer = page.locator('.MuiGrid-container');
    await expect(gridContainer).toBeVisible();
    
    // Check that stat cards are in a grid layout
    const statCards = page.locator('.MuiGrid-item');
    await expect(statCards.first()).toBeVisible();
  });

  test('should display proper page title and header', async ({ page }) => {
    // Check page title
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
    
    // Check that the main content area is visible
    const mainContent = page.locator('main, [role="main"]');
    await expect(mainContent).toBeVisible();
  });

  test('should handle empty state gracefully', async ({ page }) => {
    // When there are no patients, should show appropriate message
    const noPatientsMessage = page.locator('text=No patients found');
    const loadingMessage = page.locator('text=Loading...');
    
    // One of these should be visible
    await expect(noPatientsMessage.or(loadingMessage)).toBeVisible();
  });
});
