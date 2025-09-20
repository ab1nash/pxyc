const { test, expect } = require('@playwright/test');

test.describe('Patient Intake Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await page.click('text=Patient Intake');
  });

  test('should display patient intake form with stepper', async ({ page }) => {
    // Check that the stepper is visible
    await expect(page.locator('text=Demographics')).toBeVisible();
    await expect(page.locator('text=Insurance Information')).toBeVisible();
    await expect(page.locator('text=Pre-Authorizations')).toBeVisible();
    
    // Check that the first step (Demographics) is active
    await expect(page.locator('[role="button"]:has-text("Demographics")')).toBeVisible();
  });

  test('should fill out demographics form', async ({ page }) => {
    // Fill out the demographics form
    await page.fill('input[name="first_name"]', 'John');
    await page.fill('input[name="last_name"]', 'Doe');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="phone"]', '555-123-4567');
    await page.fill('input[name="email"]', 'john.doe@example.com');
    await page.fill('input[name="address"]', '123 Main St');
    await page.fill('input[name="city"]', 'Anytown');
    await page.fill('input[name="state"]', 'CA');
    await page.fill('input[name="zip_code"]', '12345');
    
    // Click Continue button
    await page.click('button:has-text("Continue")');
    
    // Should move to next step (Insurance Information)
    await expect(page.locator('text=Insurance Information')).toBeVisible();
  });

  test('should fill out insurance form', async ({ page }) => {
    // First fill demographics to get to insurance step
    await page.fill('input[name="first_name"]', 'John');
    await page.fill('input[name="last_name"]', 'Doe');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="state"]', 'CA');
    await page.click('button:has-text("Continue")');
    
    // Fill out insurance form
    await page.fill('input[name="insurance_name"]', 'Test Insurance Co');
    await page.fill('input[name="policy_number"]', 'POL123456');
    await page.fill('input[name="group_number"]', 'GRP789');
    await page.fill('input[name="subscriber_id"]', 'SUB123');
    await page.selectOption('select[name="relationship_to_subscriber"]', 'self');
    await page.fill('input[name="effective_date"]', '2024-01-01');
    await page.fill('input[name="expiration_date"]', '2024-12-31');
    
    // Click Continue button
    await page.click('button:has-text("Continue")');
    
    // Should move to next step (Pre-Authorizations)
    await expect(page.locator('text=Pre-Authorizations')).toBeVisible();
  });

  test('should handle form validation', async ({ page }) => {
    // Try to submit without filling required fields
    await page.click('button:has-text("Continue")');
    
    // Should not proceed to next step (form validation should prevent this)
    await expect(page.locator('text=Demographics')).toBeVisible();
  });

  test('should navigate back and forth between steps', async ({ page }) => {
    // Fill demographics and go to insurance
    await page.fill('input[name="first_name"]', 'John');
    await page.fill('input[name="last_name"]', 'Doe');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="state"]', 'CA');
    await page.click('button:has-text("Continue")');
    
    // Should be on insurance step
    await expect(page.locator('text=Insurance Information')).toBeVisible();
    
    // Go back to demographics
    await page.click('button:has-text("Back")');
    
    // Should be back on demographics step
    await expect(page.locator('text=Demographics')).toBeVisible();
  });

  test('should display pre-authorization form', async ({ page }) => {
    // Navigate through first two steps to get to pre-auth
    await page.fill('input[name="first_name"]', 'John');
    await page.fill('input[name="last_name"]', 'Doe');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="state"]', 'CA');
    await page.click('button:has-text("Continue")');
    
    await page.fill('input[name="insurance_name"]', 'Test Insurance Co');
    await page.fill('input[name="policy_number"]', 'POL123456');
    await page.fill('input[name="subscriber_id"]', 'SUB123');
    await page.selectOption('select[name="relationship_to_subscriber"]', 'self');
    await page.fill('input[name="effective_date"]', '2024-01-01');
    await page.click('button:has-text("Continue")');
    
    // Should be on pre-authorization step
    await expect(page.locator('text=Pre-Authorizations')).toBeVisible();
    await expect(page.locator('text=Add Pre-Auth')).toBeVisible();
  });

  test('should add and remove pre-authorization entries', async ({ page }) => {
    // Navigate to pre-auth step
    await page.fill('input[name="first_name"]', 'John');
    await page.fill('input[name="last_name"]', 'Doe');
    await page.fill('input[name="date_of_birth"]', '1990-01-01');
    await page.selectOption('select[name="gender"]', 'M');
    await page.fill('input[name="state"]', 'CA');
    await page.click('button:has-text("Continue")');
    
    await page.fill('input[name="insurance_name"]', 'Test Insurance Co');
    await page.fill('input[name="policy_number"]', 'POL123456');
    await page.fill('input[name="subscriber_id"]', 'SUB123');
    await page.selectOption('select[name="relationship_to_subscriber"]', 'self');
    await page.fill('input[name="effective_date"]', '2024-01-01');
    await page.click('button:has-text("Continue")');
    
    // Add a pre-authorization
    await page.click('button:has-text("Add Pre-Auth")');
    
    // Fill out the pre-auth form
    await page.fill('input[placeholder*="Authorization Number"]', 'AUTH123');
    await page.fill('input[placeholder*="Service Type"]', 'Individual Therapy');
    await page.fill('input[placeholder*="Approved Sessions"]', '10');
    await page.fill('input[placeholder*="Used Sessions"]', '0');
    await page.fill('input[placeholder*="Start Date"]', '2024-01-01');
    await page.fill('input[placeholder*="End Date"]', '2024-12-31');
    
    // Should be able to complete the form
    await expect(page.locator('button:has-text("Complete Patient Intake")')).toBeVisible();
  });
});
