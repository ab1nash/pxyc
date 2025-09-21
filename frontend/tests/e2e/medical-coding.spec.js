const { test, expect } = require('@playwright/test');
const { completePatientIntakeFlow, loginAsDoctor } = require('./helpers/test-helpers');

test.describe('Medical Coding Module', () => {
  test.beforeEach(async ({ page }) => {
    await loginAsDoctor(page);
  });

  test('Doctor can enter clinical documentation for a session', async ({ page }) => {
    // First create a patient and appointment
    await page.goto('/patient-intake');
    await completePatientIntakeFlow(page);
    
    // Create an appointment
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-15');
    await page.fill('[data-testid="appointment-time"]', '10:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Navigate to medical coding for this session
    await page.click('[data-testid="appointment-2024-01-15-10:00"]');
    await page.click('[data-testid="clinical-documentation-btn"]');
    
    // Fill clinical documentation form
    await page.fill('[data-testid="assessment"]', 'Patient presents with symptoms of major depressive disorder including persistent sadness, loss of interest in activities, sleep disturbances, and difficulty concentrating. Patient reports these symptoms have been present for 6 weeks and are impacting daily functioning.');
    
    await page.fill('[data-testid="diagnosis"]', 'Major Depressive Disorder, Single Episode, Moderate (F32.1)');
    
    await page.fill('[data-testid="treatment-plan"]', 'Continue weekly individual therapy sessions focusing on cognitive behavioral therapy techniques. Address negative thought patterns and develop coping strategies. Monitor medication compliance and side effects. Schedule follow-up in 2 weeks.');
    
    await page.fill('[data-testid="session-notes"]', 'Patient was engaged and responsive during session. Discussed recent stressors and identified maladaptive thought patterns. Patient expressed willingness to work on homework assignments.');
    
    // Add DSM codes
    await page.click('[data-testid="add-dsm-code-btn"]');
    await page.fill('[data-testid="dsm-code-0"]', 'F32.1');
    await page.fill('[data-testid="dsm-description-0"]', 'Major Depressive Disorder, Single Episode, Moderate');
    
    // Add ICD codes
    await page.click('[data-testid="add-icd-code-btn"]');
    await page.fill('[data-testid="icd-code-0"]', 'F32.1');
    await page.fill('[data-testid="icd-description-0"]', 'Major depressive disorder, single episode, moderate');
    
    // Save clinical documentation
    await page.click('[data-testid="save-clinical-docs-btn"]');
    
    // Verify documentation was saved
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Clinical documentation saved successfully');
    
    // Verify session shows as coded
    await page.goto('/schedule');
    await expect(page.locator('[data-testid="appointment-2024-01-15-10:00"]')).toHaveClass(/coded/);
  });

  test('Doctor can edit existing clinical documentation', async ({ page }) => {
    // Navigate to an existing session with documentation
    await page.goto('/schedule');
    await page.click('[data-testid="appointment-2024-01-15-10:00"]');
    await page.click('[data-testid="edit-clinical-docs-btn"]');
    
    // Update assessment
    await page.fill('[data-testid="assessment"]', 'Updated assessment: Patient shows improvement in mood and sleep patterns. Some residual symptoms remain but overall functioning has improved.');
    
    // Add additional DSM code
    await page.click('[data-testid="add-dsm-code-btn"]');
    await page.fill('[data-testid="dsm-code-1"]', 'Z71.1');
    await page.fill('[data-testid="dsm-description-1"]', 'Person with feared health complaint in whom no diagnosis is made');
    
    // Save changes
    await page.click('[data-testid="save-clinical-docs-btn"]');
    
    // Verify changes were saved
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Clinical documentation updated successfully');
  });

  test('System suggests CPT codes based on session duration and type', async ({ page }) => {
    // Create a 50-minute individual therapy session
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-16');
    await page.fill('[data-testid="appointment-time"]', '11:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Navigate to medical coding
    await page.click('[data-testid="appointment-2024-01-16-11:00"]');
    await page.click('[data-testid="clinical-documentation-btn"]');
    
    // Fill basic documentation
    await page.fill('[data-testid="assessment"]', 'Brief assessment');
    await page.fill('[data-testid="diagnosis"]', 'F32.1');
    await page.fill('[data-testid="treatment-plan"]', 'Continue therapy');
    
    // Check suggested CPT codes
    await expect(page.locator('[data-testid="suggested-cpt-codes"]')).toBeVisible();
    await expect(page.locator('[data-testid="suggested-cpt-90834"]')).toContainText('90834');
    await expect(page.locator('[data-testid="suggested-cpt-90834"]')).toContainText('45-52 minutes');
    
    // Select suggested CPT code
    await page.click('[data-testid="select-cpt-90834"]');
    
    // Verify CPT code is selected
    await expect(page.locator('[data-testid="selected-cpt-codes"]')).toContainText('90834');
  });

  test('System validates required fields before saving', async ({ page }) => {
    // Navigate to medical coding
    await page.goto('/schedule');
    await page.click('[data-testid="appointment-2024-01-15-10:00"]');
    await page.click('[data-testid="clinical-documentation-btn"]');
    
    // Try to save without required fields
    await page.click('[data-testid="save-clinical-docs-btn"]');
    
    // Check for validation errors
    await expect(page.locator('[data-testid="assessment-error"]')).toContainText('Assessment is required');
    await expect(page.locator('[data-testid="diagnosis-error"]')).toContainText('Diagnosis is required');
    await expect(page.locator('[data-testid="treatment-plan-error"]')).toContainText('Treatment plan is required');
  });

  test('Doctor can add modifiers for telehealth sessions', async ({ page }) => {
    // Create a telehealth appointment
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-17');
    await page.fill('[data-testid="appointment-time"]', '15:00');
    await page.fill('[data-testid="appointment-duration"]', '45');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.check('[data-testid="is-telehealth"]');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Navigate to medical coding
    await page.click('[data-testid="appointment-2024-01-17-15:00"]');
    await page.click('[data-testid="clinical-documentation-btn"]');
    
    // Fill documentation
    await page.fill('[data-testid="assessment"]', 'Telehealth assessment');
    await page.fill('[data-testid="diagnosis"]', 'F32.1');
    await page.fill('[data-testid="treatment-plan"]', 'Continue telehealth therapy');
    
    // Check that telehealth modifier is suggested
    await expect(page.locator('[data-testid="suggested-modifiers"]')).toContainText('95');
    await expect(page.locator('[data-testid="suggested-modifiers"]')).toContainText('Telehealth');
    
    // Select modifier
    await page.click('[data-testid="select-modifier-95"]');
    
    // Save documentation
    await page.click('[data-testid="save-clinical-docs-btn"]');
    
    // Verify modifier was saved
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Clinical documentation saved successfully');
  });

  test('Doctor can view coding history for a patient', async ({ page }) => {
    // Navigate to patient details
    await page.goto('/patients');
    await page.click('[data-testid="patient-row-0"]');
    
    // Click on clinical documentation tab
    await page.click('[data-testid="clinical-docs-tab"]');
    
    // Verify previous sessions are listed
    await expect(page.locator('[data-testid="session-2024-01-15-10:00"]')).toBeVisible();
    await expect(page.locator('[data-testid="session-2024-01-15-10:00"]')).toContainText('Coded');
    await expect(page.locator('[data-testid="session-2024-01-15-10:00"]')).toContainText('90834');
    
    // Click on a session to view details
    await page.click('[data-testid="session-2024-01-15-10:00"]');
    
    // Verify session details are displayed
    await expect(page.locator('[data-testid="session-assessment"]')).toContainText('Patient presents with symptoms');
    await expect(page.locator('[data-testid="session-diagnosis"]')).toContainText('F32.1');
    await expect(page.locator('[data-testid="session-cpt-codes"]')).toContainText('90834');
  });
});
