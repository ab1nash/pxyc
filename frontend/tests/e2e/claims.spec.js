const { test, expect } = require('@playwright/test');
const { completePatientIntakeFlow, loginAsDoctor } = require('./helpers/test-helpers');

test.describe('Claims Module', () => {
  test.beforeEach(async ({ page }) => {
    await loginAsDoctor(page);
  });

  test('System can generate claim from coded session', async ({ page }) => {
    // First create a patient, appointment, and clinical documentation
    await page.goto('/patient-intake');
    await completePatientIntakeFlow(page);
    
    // Create and code an appointment
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-15');
    await page.fill('[data-testid="appointment-time"]', '10:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Add clinical documentation
    await page.click('[data-testid="appointment-2024-01-15-10:00"]');
    await page.click('[data-testid="clinical-documentation-btn"]');
    await page.fill('[data-testid="assessment"]', 'Patient assessment');
    await page.fill('[data-testid="diagnosis"]', 'F32.1');
    await page.fill('[data-testid="treatment-plan"]', 'Treatment plan');
    await page.click('[data-testid="select-cpt-90834"]');
    await page.click('[data-testid="save-clinical-docs-btn"]');
    
    // Navigate to claims page
    await page.goto('/claims');
    
    // Check that coded session appears in claims list
    await expect(page.locator('[data-testid="claim-session-2024-01-15-10:00"]')).toBeVisible();
    await expect(page.locator('[data-testid="claim-session-2024-01-15-10:00"]')).toContainText('John Doe');
    await expect(page.locator('[data-testid="claim-session-2024-01-15-10:00"]')).toContainText('90834');
    await expect(page.locator('[data-testid="claim-session-2024-01-15-10:00"]')).toContainText('Draft');
    
    // Generate claim
    await page.click('[data-testid="generate-claim-btn-2024-01-15-10:00"]');
    
    // Verify claim generation form
    await expect(page.locator('[data-testid="claim-generation-form"]')).toBeVisible();
    await expect(page.locator('[data-testid="patient-name"]')).toContainText('John Doe');
    await expect(page.locator('[data-testid="cpt-codes"]')).toContainText('90834');
    await expect(page.locator('[data-testid="diagnosis-codes"]')).toContainText('F32.1');
    
    // Fill claim details
    await page.fill('[data-testid="claim-amount"]', '150.00');
    await page.fill('[data-testid="notes"]', 'Individual therapy session');
    
    // Generate claim
    await page.click('[data-testid="create-claim-btn"]');
    
    // Verify claim was created
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Claim generated successfully');
    
    // Verify claim appears in claims list with generated status
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('Generated');
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('$150.00');
  });

  test('System can submit claim to insurance', async ({ page }) => {
    // Navigate to claims page
    await page.goto('/claims');
    
    // Find a generated claim
    await page.click('[data-testid="claim-2024-01-15-10:00"]');
    
    // Submit claim
    await page.click('[data-testid="submit-claim-btn"]');
    
    // Verify submission form
    await expect(page.locator('[data-testid="claim-submission-form"]')).toBeVisible();
    await expect(page.locator('[data-testid="payer-name"]')).toContainText('Test Insurance');
    await expect(page.locator('[data-testid="policy-number"]')).toContainText('POL123456');
    
    // Submit to insurance
    await page.click('[data-testid="confirm-submit-btn"]');
    
    // Verify claim was submitted
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Claim submitted successfully');
    
    // Verify claim status changed to submitted
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('Submitted');
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('2024-01-15');
  });

  test('System can track claim status updates', async ({ page }) => {
    // Navigate to claims page
    await page.goto('/claims');
    
    // Find a submitted claim
    await page.click('[data-testid="claim-2024-01-15-10:00"]');
    
    // Update claim status to approved
    await page.click('[data-testid="update-status-btn"]');
    await page.selectOption('[data-testid="new-status"]', 'approved');
    await page.fill('[data-testid="approved-amount"]', '120.00');
    await page.fill('[data-testid="status-notes"]', 'Claim approved with adjustment');
    await page.click('[data-testid="save-status-update-btn"]');
    
    // Verify status was updated
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Claim status updated successfully');
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('Approved');
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('$120.00');
  });

  test('System can handle claim denials and appeals', async ({ page }) => {
    // Navigate to claims page
    await page.goto('/claims');
    
    // Find a submitted claim
    await page.click('[data-testid="claim-2024-01-15-10:00"]');
    
    // Update claim status to denied
    await page.click('[data-testid="update-status-btn"]');
    await page.selectOption('[data-testid="new-status"]', 'denied');
    await page.fill('[data-testid="denial-reason"]', 'Medical necessity not established');
    await page.fill('[data-testid="status-notes"]', 'Additional documentation required');
    await page.click('[data-testid="save-status-update-btn"]');
    
    // Verify denial was recorded
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('Denied');
    await expect(page.locator('[data-testid="denial-reason"]')).toContainText('Medical necessity not established');
    
    // Submit appeal
    await page.click('[data-testid="submit-appeal-btn"]');
    
    // Fill appeal form
    await page.fill('[data-testid="appeal-justification"]', 'Patient meets criteria for medical necessity based on DSM-5 criteria and treatment guidelines. Additional documentation attached.');
    await page.fill('[data-testid="appeal-notes"]', 'Appeal submitted with supporting clinical evidence');
    await page.click('[data-testid="submit-appeal-confirm-btn"]');
    
    // Verify appeal was submitted
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Appeal submitted successfully');
    await expect(page.locator('[data-testid="claim-2024-01-15-10:00"]')).toContainText('Appeal Pending');
  });

  test('System can generate claim reports and analytics', async ({ page }) => {
    // Navigate to claims page
    await page.goto('/claims');
    
    // Check analytics dashboard
    await expect(page.locator('[data-testid="claims-analytics"]')).toBeVisible();
    await expect(page.locator('[data-testid="total-claims"]')).toContainText('1');
    await expect(page.locator('[data-testid="approved-claims"]')).toContainText('1');
    await expect(page.locator('[data-testid="denied-claims"]')).toContainText('0');
    await expect(page.locator('[data-testid="total-amount"]')).toContainText('$120.00');
    
    // Generate claims report
    await page.click('[data-testid="generate-report-btn"]');
    
    // Select report parameters
    await page.fill('[data-testid="report-start-date"]', '2024-01-01');
    await page.fill('[data-testid="report-end-date"]', '2024-01-31');
    await page.selectOption('[data-testid="report-format"]', 'pdf');
    await page.click('[data-testid="generate-report-confirm-btn"]');
    
    // Verify report was generated
    await expect(page.locator('[data-testid="success-message"]')).toContainText('Report generated successfully');
  });

  test('System validates claim data before submission', async ({ page }) => {
    // Navigate to claims page
    await page.goto('/claims');
    
    // Try to generate claim for uncoded session
    await page.click('[data-testid="generate-claim-btn-uncoded-session"]');
    
    // Check for validation error
    await expect(page.locator('[data-testid="validation-error"]')).toContainText('Session must be coded before generating claim');
    
    // Try to submit claim without required fields
    await page.click('[data-testid="claim-2024-01-15-10:00"]');
    await page.click('[data-testid="submit-claim-btn"]');
    
    // Clear required fields
    await page.fill('[data-testid="payer-name"]', '');
    await page.click('[data-testid="confirm-submit-btn"]');
    
    // Check for validation errors
    await expect(page.locator('[data-testid="payer-name-error"]')).toContainText('Payer name is required');
  });

  test('System can batch process multiple claims', async ({ page }) => {
    // Create multiple coded sessions
    // ... (setup code for multiple sessions)
    
    // Navigate to claims page
    await page.goto('/claims');
    
    // Select multiple claims for batch processing
    await page.check('[data-testid="claim-checkbox-1"]');
    await page.check('[data-testid="claim-checkbox-2"]');
    await page.check('[data-testid="claim-checkbox-3"]');
    
    // Batch submit claims
    await page.click('[data-testid="batch-submit-btn"]');
    await page.click('[data-testid="confirm-batch-submit-btn"]');
    
    // Verify batch submission
    await expect(page.locator('[data-testid="success-message"]')).toContainText('3 claims submitted successfully');
    
    // Verify all selected claims are now submitted
    await expect(page.locator('[data-testid="claim-1"]')).toContainText('Submitted');
    await expect(page.locator('[data-testid="claim-2"]')).toContainText('Submitted');
    await expect(page.locator('[data-testid="claim-3"]')).toContainText('Submitted');
  });
});
