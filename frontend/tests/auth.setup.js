/**
 * Authentication Setup for Playwright Tests
 * 
 * This setup script logs in once and saves the authenticated state.
 * Other tests can reuse this state to avoid repeated logins.
 */
const { test, expect } = require('@playwright/test');
const path = require('path');

const authFile = path.join(__dirname, '../.auth/user.json');

test('authenticate', async ({ page, request }) => {
  // Navigate to login page
  await page.goto('/login');
  
  // Fill in login credentials
  // Using default credentials - adjust these based on your test user
  await page.fill('input[name="username"]', 'admin');
  await page.fill('input[name="password"]', 'admin123');
  
  // Click login button using visible text (matches user experience)
  await page.getByRole('button', { name: 'Sign In' }).click();
  
  // Wait for successful login - should redirect to dashboard
  await page.waitForURL(/.*\/(dashboard)?/, { timeout: 15000 });
  
  // Wait for page to fully load after redirect
  await page.waitForLoadState('networkidle', { timeout: 15000 });
  
  // Verify we're authenticated by checking for navigation menu
  // Dashboard text appears in both the nav menu and possibly the page heading
  await expect(page.getByText('Dashboard').first()).toBeVisible({ timeout: 10000 });
  
  // Save signed-in state to 'authFile'
  await page.context().storageState({ path: authFile });
  
  console.log('✓ Authentication setup complete');
});

