const { test, expect } = require('@playwright/test');

test.describe('Navigation Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should have working navigation menu', async ({ page }) => {
    // Test all navigation items
    const navItems = [
      { text: 'Dashboard', expectedTitle: 'Dashboard' },
      { text: 'Patient Intake', expectedTitle: 'Patient Intake' },
      { text: 'Schedule', expectedTitle: 'Schedule' },
      { text: 'Session Coding', expectedTitle: 'Session Coding' },
      { text: 'Claims', expectedTitle: 'Claims' }
    ];

    for (const item of navItems) {
      await page.click(`text=${item.text}`);
      await expect(page.locator(`h1:has-text("${item.expectedTitle}")`)).toBeVisible();
    }
  });

  test('should highlight active navigation item', async ({ page }) => {
    // Click on Patient Intake
    await page.click('text=Patient Intake');
    
    // The navigation item should be highlighted/selected
    const activeNavItem = page.locator('text=Patient Intake').locator('..');
    await expect(activeNavItem).toHaveClass(/Mui-selected/);
  });

  test('should maintain navigation state on page refresh', async ({ page }) => {
    // Navigate to Patient Intake
    await page.click('text=Patient Intake');
    await expect(page.locator('h1:has-text("Patient Intake")')).toBeVisible();
    
    // Refresh the page
    await page.reload();
    
    // Should still be on Patient Intake page
    await expect(page.locator('h1:has-text("Patient Intake")')).toBeVisible();
  });

  test('should have accessible navigation', async ({ page }) => {
    // Check that navigation items are keyboard accessible
    await page.keyboard.press('Tab');
    
    // Should be able to navigate with keyboard
    const firstNavItem = page.locator('text=Dashboard');
    await expect(firstNavItem).toBeFocused();
  });

  test('should display app branding consistently', async ({ page }) => {
    // Check that the app title is visible on all pages
    const pages = ['Dashboard', 'Patient Intake', 'Schedule', 'Session Coding', 'Claims'];
    
    for (const pageName of pages) {
      await page.click(`text=${pageName}`);
      await expect(page.locator('text=Pxyc - Behavioral Health RCM')).toBeVisible();
    }
  });

  test('should handle navigation with browser back/forward', async ({ page }) => {
    // Start on Dashboard
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
    
    // Navigate to Patient Intake
    await page.click('text=Patient Intake');
    await expect(page.locator('h1:has-text("Patient Intake")')).toBeVisible();
    
    // Use browser back button
    await page.goBack();
    await expect(page.locator('h1:has-text("Dashboard")')).toBeVisible();
    
    // Use browser forward button
    await page.goForward();
    await expect(page.locator('h1:has-text("Patient Intake")')).toBeVisible();
  });

  test('should have proper navigation structure', async ({ page }) => {
    // Check that navigation is in a proper list structure
    const navList = page.locator('ul, [role="list"]');
    await expect(navList).toBeVisible();
    
    // Check that navigation items are list items
    const navItems = page.locator('li, [role="listitem"]');
    await expect(navItems).toHaveCount(5); // 5 navigation items
  });
});
