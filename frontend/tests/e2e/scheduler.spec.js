const { test, expect } = require('@playwright/test');
const { completePatientIntakeFlow, loginAsDoctor } = require('./helpers/test-helpers');

test.describe('Scheduler Module', () => {
  test.beforeEach(async ({ page }) => {
    await loginAsDoctor(page);
  });

  test('Doctor can view schedule with appointments and pre-auth info', async ({ page }) => {
    // First, create a patient with pre-auth
    await page.goto('/patient-intake');
    await completePatientIntakeFlow(page, {
      demographics: {
        firstName: 'John',
        lastName: 'Doe',
        dateOfBirth: '1980-01-01',
        gender: 'M',
        phone: '555-0123',
        email: 'john.doe@example.com',
        address: '123 Main St',
        city: 'Anytown',
        state: 'CA',
        zipCode: '12345'
      },
      insurance: {
        insuranceName: 'Test Insurance',
        policyNumber: 'POL123456',
        groupNumber: 'GRP789',
        subscriberId: 'SUB123',
        relationshipToSubscriber: 'self',
        effectiveDate: '2024-01-01',
        expirationDate: '2024-12-31'
      },
      preAuths: [{
        authNumber: 'AUTH001',
        serviceType: 'INDIVIDUAL_THERAPY',
        approvedSessions: 8,
        startDate: '2024-01-01',
        endDate: '2024-03-31',
        payerName: 'Test Insurance',
        notes: 'Initial authorization for therapy'
      }]
    });

    // Navigate to scheduler
    await page.goto('/schedule');
    
    // Check that schedule page loads
    await expect(page.locator('h1')).toContainText('Schedule');
    
    // Check that calendar is visible
    await expect(page.locator('[data-testid="calendar"]')).toBeVisible();
    
    // Create an appointment
    await page.click('[data-testid="new-appointment-btn"]');
    
    // Fill appointment form
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    
    await page.fill('[data-testid="appointment-date"]', '2024-01-15');
    await page.fill('[data-testid="appointment-time"]', '10:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.check('[data-testid="is-telehealth"]');
    
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Verify appointment appears in calendar
    await expect(page.locator('[data-testid="appointment-2024-01-15-10:00"]')).toBeVisible();
    
    // Check that pre-auth info is displayed
    await page.click('[data-testid="appointment-2024-01-15-10:00"]');
    await expect(page.locator('[data-testid="pre-auth-info"]')).toContainText('AUTH001');
    await expect(page.locator('[data-testid="pre-auth-info"]')).toContainText('8 sessions approved');
    await expect(page.locator('[data-testid="pre-auth-info"]')).toContainText('7 sessions remaining');
  });

  test('Doctor can add pre-auth for existing patient', async ({ page }) => {
    // Navigate to patients page and select a patient
    await page.goto('/patients');
    await page.click('[data-testid="patient-row-0"]');
    
    // Click on pre-auth tab
    await page.click('[data-testid="pre-auth-tab"]');
    
    // Add new pre-auth
    await page.click('[data-testid="add-pre-auth-btn"]');
    
    // Fill pre-auth form
    await page.fill('[data-testid="auth-number"]', 'AUTH002');
    await page.selectOption('[data-testid="service-type"]', 'group_therapy');
    await page.fill('[data-testid="approved-sessions"]', '12');
    await page.fill('[data-testid="start-date"]', '2024-02-01');
    await page.fill('[data-testid="end-date"]', '2024-05-31');
    await page.fill('[data-testid="payer-name"]', 'Another Insurance');
    await page.fill('[data-testid="notes"]', 'Group therapy authorization');
    
    await page.click('[data-testid="save-pre-auth-btn"]');
    
    // Verify pre-auth was added
    await expect(page.locator('[data-testid="pre-auth-AUTH002"]')).toBeVisible();
    await expect(page.locator('[data-testid="pre-auth-AUTH002"]')).toContainText('Group Therapy');
    await expect(page.locator('[data-testid="pre-auth-AUTH002"]')).toContainText('12 sessions');
  });

  test('Doctor can edit existing pre-auth', async ({ page }) => {
    // Navigate to patients page and select a patient with existing pre-auth
    await page.goto('/patients');
    await page.click('[data-testid="patient-row-0"]');
    await page.click('[data-testid="pre-auth-tab"]');
    
    // Click edit on existing pre-auth
    await page.click('[data-testid="edit-pre-auth-AUTH001"]');
    
    // Update pre-auth
    await page.fill('[data-testid="approved-sessions"]', '10');
    await page.fill('[data-testid="notes"]', 'Updated authorization');
    
    await page.click('[data-testid="save-pre-auth-btn"]');
    
    // Verify changes were saved
    await expect(page.locator('[data-testid="pre-auth-AUTH001"]')).toContainText('10 sessions');
    await expect(page.locator('[data-testid="pre-auth-AUTH001"]')).toContainText('Updated authorization');
  });

  test('Schedule shows pre-auth warnings when sessions are running low', async ({ page }) => {
    // Create a patient with low remaining sessions
    await page.goto('/patient-intake');
    await completePatientIntakeFlow(page, {
      preAuths: [{
        authNumber: 'AUTH003',
        serviceType: 'INDIVIDUAL_THERAPY',
        approvedSessions: 8,
        usedSessions: 6, // Only 2 sessions remaining
        startDate: '2024-01-01',
        endDate: '2024-03-31',
        payerName: 'Test Insurance'
      }]
    });

    // Create an appointment
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-20');
    await page.fill('[data-testid="appointment-time"]', '14:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Check for pre-auth warning
    await page.click('[data-testid="appointment-2024-01-20-14:00"]');
    await expect(page.locator('[data-testid="pre-auth-warning"]')).toBeVisible();
    await expect(page.locator('[data-testid="pre-auth-warning"]')).toContainText('Only 2 sessions remaining');
  });

  test('Schedule prevents double booking', async ({ page }) => {
    // Create first appointment
    await page.goto('/schedule');
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'John Doe');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-15');
    await page.fill('[data-testid="appointment-time"]', '10:00');
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Try to create conflicting appointment
    await page.click('[data-testid="new-appointment-btn"]');
    await page.fill('[data-testid="patient-search"]', 'Jane Smith');
    await page.click('[data-testid="patient-option-0"]');
    await page.fill('[data-testid="appointment-date"]', '2024-01-15');
    await page.fill('[data-testid="appointment-time"]', '10:30'); // Overlapping time
    await page.fill('[data-testid="appointment-duration"]', '50');
    await page.selectOption('[data-testid="service-type"]', 'INDIVIDUAL_THERAPY');
    await page.click('[data-testid="save-appointment-btn"]');
    
    // Check for conflict warning
    await expect(page.locator('[data-testid="conflict-warning"]')).toBeVisible();
    await expect(page.locator('[data-testid="conflict-warning"]')).toContainText('Time slot conflict');
  });
});
