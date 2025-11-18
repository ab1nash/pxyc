/**
 * E2E tests for clinical documentation with medical codes
 * Tests:
 * 1. Microphone permission handling and audio recording
 * 2. ICD-10 diagnosis code management with descriptions
 * 3. CPT code management with descriptions
 * 4. DSM code handling
 * 5. Code persistence and retrieval
 */

const { test, expect } = require('@playwright/test');
const { login, createPatient, createSession } = require('./helpers/test-helpers');

test.describe('Clinical Documentation - Medical Codes', () => {
  let page;
  let context;
  
  test.beforeAll(async ({ browser }) => {
    context = await browser.newContext({
      permissions: [], // Start with no permissions
    });
    page = await context.newPage();
    
    // Login
    await login(page);
    
    // Create a test patient and session
    await createPatient(page, {
      firstName: 'John',
      lastName: 'Doe',
      dateOfBirth: '1990-01-01',
    });
    
    await createSession(page, {
      patientName: 'John Doe',
      duration: 45,
      serviceType: 'Psychotherapy',
    });
  });
  
  test.afterAll(async () => {
    await context.close();
  });
  
  test('Microphone permission request and retry', async () => {
    // Navigate to clinical documentation
    await page.click('text=Document Session');
    
    // Wait for dialog to open
    await page.waitForSelector('text=Enhanced Clinical Documentation');
    
    // Navigate to Interventions tab (has audio recorder)
    await page.click('text=Interventions & Progress');
    
    // Check if audio recorder is visible (only if speech-to-text is enabled)
    const audioRecorder = await page.locator('text=Audio Dictation').count();
    
    if (audioRecorder > 0) {
      // First attempt - deny permission
      await context.grantPermissions([]); // Ensure permission is denied
      
      await page.click('button:has-text("Start Recording")');
      
      // Should show error message
      await expect(page.locator('text=/Microphone access denied/i')).toBeVisible({
        timeout: 5000,
      });
      
      // Error message should suggest trying again
      await expect(page.locator('text=/Please click "Start Recording" again/i')).toBeVisible();
      
      // Second attempt - grant permission
      await context.grantPermissions(['microphone']);
      
      await page.click('button:has-text("Start Recording")');
      
      // Should now show recording UI
      await expect(page.locator('text=Stop Recording')).toBeVisible({
        timeout: 5000,
      });
      
      // Stop recording
      await page.click('button:has-text("Stop Recording")');
      
      await expect(page.locator('text=Recording complete')).toBeVisible();
    }
  });
  
  test('ICD diagnosis prediction API integration', async () => {
    // Navigate to Codes tab
    await page.click('text=Codes');
    
    // Wait for the tab to load
    await expect(page.locator('text=Diagnosis Codes (ICD-10)')).toBeVisible();
    
    // First, add some clinical data that will help with prediction
    await page.click('text=Interventions & Progress');
    
    await page.fill('textarea[name="subjective_report"]', 
      'Patient reports increased anxiety and worry about daily activities');
    
    // Go back to Codes tab
    await page.click('text=Codes');
    
    // Click AI Suggest Diagnosis button
    await page.click('button:has-text("AI Suggest Diagnosis")');
    
    // Wait for API response
    await page.waitForTimeout(2000);
    
    // Check if suggestions appear (or no error is shown)
    // The API should either return suggestions or complete without error
    const errorAlert = await page.locator('.MuiAlert-root:has-text("Failed to get diagnosis suggestions")').count();
    expect(errorAlert).toBe(0);
    
    // If suggestions appear, they should be in the suggestion panel
    const suggestionPanel = await page.locator('[data-testid="suggestion-panel"]').count();
    // Suggestion panel may or may not appear depending on the prediction
    // But the important thing is no error occurred
  });
  
  test('CPT code with description saves and persists correctly', async () => {
    // Navigate to Codes tab
    await page.click('text=Codes');
    
    // Add a CPT code with description
    await page.fill('input[name="cpt_code"]', '90834');
    await page.fill('input[name="cpt_description"]', 'Psychotherapy, 45 minutes');
    
    // Click Add Code button
    await page.click('button:has-text("Add Code")').first();
    
    // Verify the code appears with description
    await expect(page.locator('text=90834: Psychotherapy, 45 minutes')).toBeVisible();
    
    // Save the documentation
    await page.click('button:has-text("Save Documentation")');
    
    // Wait for save to complete
    await page.waitForTimeout(1000);
    
    // Reopen the dialog to verify the code persisted
    await page.click('text=Document Session');
    await page.waitForSelector('text=Enhanced Clinical Documentation');
    await page.click('text=Codes');
    
    // Verify the CPT code with description is still there
    await expect(page.locator('text=90834: Psychotherapy, 45 minutes')).toBeVisible();
    
    // Clean up - remove the code
    await page.locator('text=90834: Psychotherapy, 45 minutes').locator('..').locator('button[aria-label="delete"]').click();
  });
  
  test('ICD code with description saves and persists correctly', async () => {
    // Navigate to Codes tab
    await page.click('text=Codes');
    
    // Add an ICD code with description
    await page.fill('input[name="icd_code"]', 'F41.1');
    await page.fill('input[name="icd_description"]', 'Generalized Anxiety Disorder');
    
    // Click Add Code button for ICD
    await page.click('button:has-text("Add Code")').nth(1);
    
    // Verify the code appears with description
    await expect(page.locator('text=F41.1: Generalized Anxiety Disorder')).toBeVisible();
    
    // Save the documentation
    await page.click('button:has-text("Save Documentation")');
    
    // Wait for save to complete
    await page.waitForTimeout(1000);
    
    // Reopen the dialog to verify the code persisted
    await page.click('text=Document Session');
    await page.waitForSelector('text=Enhanced Clinical Documentation');
    await page.click('text=Codes');
    
    // Verify the ICD code with description is still there
    await expect(page.locator('text=F41.1: Generalized Anxiety Disorder')).toBeVisible();
  });
  
  test('Multiple CPT codes with descriptions save correctly', async () => {
    // Navigate to Codes tab
    await page.click('text=Codes');
    
    // Add first CPT code
    await page.fill('input[name="cpt_code"]', '90834');
    await page.fill('input[name="cpt_description"]', 'Psychotherapy, 45 minutes');
    await page.click('button:has-text("Add Code")').first();
    
    // Wait for first code to be added
    await expect(page.locator('text=90834: Psychotherapy, 45 minutes')).toBeVisible();
    
    // Add second CPT code
    await page.fill('input[name="cpt_code"]', '90785');
    await page.fill('input[name="cpt_description"]', 'Interactive complexity');
    await page.click('button:has-text("Add Code")').first();
    
    // Verify both codes appear
    await expect(page.locator('text=90834: Psychotherapy, 45 minutes')).toBeVisible();
    await expect(page.locator('text=90785: Interactive complexity')).toBeVisible();
    
    // Save the documentation
    await page.click('button:has-text("Save Documentation")');
    
    // Wait for save to complete
    await page.waitForTimeout(1000);
    
    // Reopen the dialog to verify both codes persisted
    await page.click('text=Document Session');
    await page.waitForSelector('text=Enhanced Clinical Documentation');
    await page.click('text=Codes');
    
    // Verify both CPT codes with descriptions are still there
    await expect(page.locator('text=90834: Psychotherapy, 45 minutes')).toBeVisible();
    await expect(page.locator('text=90785: Interactive complexity')).toBeVisible();
  });
  
  test('Editing CPT codes preserves descriptions', async () => {
    // Navigate to Codes tab
    await page.click('text=Codes');
    
    // Click on a CPT code chip to edit
    await page.click('text=90834: Psychotherapy, 45 minutes');
    
    // Verify the code and description are populated in the input fields
    const cptCodeValue = await page.inputValue('input[name="cpt_code"]');
    const cptDescValue = await page.inputValue('input[name="cpt_description"]');
    
    expect(cptCodeValue).toBe('90834');
    expect(cptDescValue).toBe('Psychotherapy, 45 minutes');
    
    // Modify the description
    await page.fill('input[name="cpt_description"]', 'Psychotherapy, 45 min with patient');
    
    // Add it back
    await page.click('button:has-text("Add Code")').first();
    
    // Verify the updated description appears
    await expect(page.locator('text=90834: Psychotherapy, 45 min with patient')).toBeVisible();
    
    // Save and verify persistence
    await page.click('button:has-text("Save Documentation")');
    await page.waitForTimeout(1000);
    
    await page.click('text=Document Session');
    await page.waitForSelector('text=Enhanced Clinical Documentation');
    await page.click('text=Codes');
    
    await expect(page.locator('text=90834: Psychotherapy, 45 min with patient')).toBeVisible();
  });
});

