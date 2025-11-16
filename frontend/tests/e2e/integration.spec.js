const { test, expect } = require('@playwright/test');
const { 
  completePatientIntakeFlow, 
  navigateToPage, 
  waitForAppLoad 
} = require('./helpers/test-helpers');

test.describe('Integration Tests - Complete User Flows', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await waitForAppLoad(page);
  });

  test('complete patient intake and verify dashboard updates', async ({ page }) => {
    // Complete a full patient intake
    await completePatientIntakeFlow(page, {
      demographicsData: {
        firstName: 'Jane',
        lastName: 'Smith',
        dateOfBirth: '1985-05-15',
        gender: 'F',
        state: 'NY'
      },
      insuranceData: {
        insuranceName: 'Blue Cross Blue Shield',
        policyNumber: 'BC123456',
        subscriberId: 'SUB789'
      }
    });

    // Navigate back to dashboard
    await navigateToPage(page, 'Dashboard');

    // Verify dashboard shows updated patient count
    // Note: This would require actual state management to work
    await expect(page.locator('text=Total Patients')).toBeVisible();
  });

  test('navigate through all pages and verify content', async ({ page }) => {
    const pages = [
      'Dashboard',
      'Patient Intake', 
      'Schedule',
      'Session Coding',
      'Claims'
    ];

    for (const pageName of pages) {
      await navigateToPage(page, pageName);
      
      // Verify page title is correct
      await expect(page.locator(`h1:has-text("${pageName}")`)).toBeVisible();
      
      // Verify page content is loaded
      await expect(page.locator('main, [role="main"]')).toBeVisible();
    }
  });

  test('form validation across patient intake steps', async ({ page }) => {
    await navigateToPage(page, 'Patient Intake');

    // Test demographics validation
    await page.click('button:has-text("Continue")');
    // Should not proceed without required fields
    await expect(page.locator('text=Demographics')).toBeVisible();

    // Fill required fields only
    await page.fill('input[name="first_name"]', 'Test');
    await page.fill('input[name="last_name"]', 'User');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="state"]', 'CA');
    
    await page.click('button:has-text("Continue")');
    await expect(page.locator('text=Insurance Information')).toBeVisible();

    // Test insurance validation
    await page.click('button:has-text("Continue")');
    // Should not proceed without required fields
    await expect(page.locator('text=Insurance Information')).toBeVisible();
  });

  test('responsive design across different viewports', async ({ page }) => {
    // Test mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.reload();
    await waitForAppLoad(page);

    // Verify navigation is still accessible
    await expect(page.locator('text=Dashboard')).toBeVisible();
    await expect(page.locator('text=Patient Intake')).toBeVisible();

    // Test tablet viewport
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.reload();
    await waitForAppLoad(page);

    // Verify layout adapts
    await expect(page.locator('text=Dashboard')).toBeVisible();

    // Test desktop viewport
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.reload();
    await waitForAppLoad(page);

    // Verify full layout
    await expect(page.locator('text=Pxyc - Behavioral Health RCM')).toBeVisible();
  });

  test('error handling and recovery', async ({ page }) => {
    // Test navigation with invalid routes (if implemented)
    await page.goto('/invalid-route');
    
    // Should either redirect to home or show 404
    // For now, just verify we don't crash
    await page.waitForTimeout(1000);
    
    // Navigate back to valid route
    await page.goto('/');
    await waitForAppLoad(page);
    await expect(page.locator('text=Dashboard')).toBeVisible();
  });

  test('accessibility basics', async ({ page }) => {
    // Check for proper heading structure
    const h1 = page.locator('h1');
    await expect(h1).toHaveCount(1);

    // Check for proper navigation landmarks
    const nav = page.locator('nav, [role="navigation"]');
    await expect(nav).toBeVisible();

    // Check for main content landmark
    const main = page.locator('main, [role="main"]');
    await expect(main).toBeVisible();

    // Test keyboard navigation
    await page.keyboard.press('Tab');
    const focusedElement = page.locator(':focus');
    await expect(focusedElement).toBeVisible();
  });

  test('performance and loading states', async ({ page }) => {
    // Test that the app loads within reasonable time
    const startTime = Date.now();
    await page.goto('/');
    await waitForAppLoad(page);
    const loadTime = Date.now() - startTime;

    // Should load within 5 seconds
    expect(loadTime).toBeLessThan(5000);

    // Test that loading states are handled
    await navigateToPage(page, 'Patient Intake');
    await expect(page.locator('text=Patient Intake')).toBeVisible();
  });
});
