/**
 * Test helper functions for E2E tests
 */

/**
 * Login helper for tests that need to authenticate manually
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {Object} credentials - Login credentials
 */
async function login(page, credentials = { username: 'admin', password: 'admin123' }) {
  await page.goto('/login');
  await page.fill('input[name="username"]', credentials.username);
  await page.fill('input[name="password"]', credentials.password);
  await page.getByRole('button', { name: 'Sign In' }).click();
  await page.waitForURL(/.*\/(dashboard)?/, { timeout: 10000 });
}

/**
 * Fill out a complete patient demographics form
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {Object} patientData - Patient data object
 */
async function fillDemographicsForm(page, patientData = {}) {
  const defaultData = {
    firstName: 'John',
    lastName: 'Doe',
    dateOfBirth: '1990-01-01',
    gender: 'M',
    phone: '555-123-4567',
    email: 'john.doe@example.com',
    address: '123 Main St',
    city: 'Anytown',
    state: 'CA',
    zipCode: '12345'
  };

  const data = { ...defaultData, ...patientData };

  await page.fill('input[name="first_name"]', data.firstName);
  await page.fill('input[name="last_name"]', data.lastName);
  await page.fill('input[name="date_of_birth"]', data.dateOfBirth);
  await page.selectOption('select[name="gender"]', data.gender);
  await page.fill('input[name="phone"]', data.phone);
  await page.fill('input[name="email"]', data.email);
  await page.fill('input[name="address"]', data.address);
  await page.fill('input[name="city"]', data.city);
  await page.fill('input[name="state"]', data.state);
  await page.fill('input[name="zip_code"]', data.zipCode);
}

/**
 * Fill out a complete insurance form
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {Object} insuranceData - Insurance data object
 */
async function fillInsuranceForm(page, insuranceData = {}) {
  const defaultData = {
    insuranceName: 'Test Insurance Co',
    policyNumber: 'POL123456',
    groupNumber: 'GRP789',
    subscriberId: 'SUB123',
    relationship: 'self',
    effectiveDate: '2024-01-01',
    expirationDate: '2024-12-31'
  };

  const data = { ...defaultData, ...insuranceData };

  await page.fill('input[name="insurance_name"]', data.insuranceName);
  await page.fill('input[name="policy_number"]', data.policyNumber);
  await page.fill('input[name="group_number"]', data.groupNumber);
  await page.fill('input[name="subscriber_id"]', data.subscriberId);
  await page.selectOption('select[name="relationship_to_subscriber"]', data.relationship);
  await page.fill('input[name="effective_date"]', data.effectiveDate);
  await page.fill('input[name="expiration_date"]', data.expirationDate);
}

/**
 * Navigate through the patient intake flow
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {Object} options - Options for the flow
 */
async function completePatientIntakeFlow(page, options = {}) {
  const { 
    demographicsData = {}, 
    insuranceData = {}, 
    skipPreAuth = false 
  } = options;

  // Start patient intake
  await page.getByText('Patient Intake').click();
  await page.waitForLoadState('networkidle');

  // Fill demographics
  await fillDemographicsForm(page, demographicsData);
  await page.getByRole('button', { name: 'Continue' }).click();
  await page.waitForLoadState('networkidle');

  // Fill insurance
  await fillInsuranceForm(page, insuranceData);
  await page.getByRole('button', { name: 'Continue' }).click();
  await page.waitForLoadState('networkidle');

  if (!skipPreAuth) {
    // Complete pre-authorization step
    await page.getByRole('button', { name: 'Complete Patient Intake' }).click();
  }
}

/**
 * Wait for the app to be fully loaded
 * @param {import('@playwright/test').Page} page - Playwright page object
 */
async function waitForAppLoad(page) {
  await page.waitForLoadState('networkidle');
  await page.getByText('Turtle RCM').waitFor();
}

/**
 * Get the frontend URL from environment variables
 * @returns {string} The frontend URL
 */
function getFrontendUrl() {
  return process.env.REACT_APP_FRONTEND_URL || `http://localhost:${process.env.REACT_APP_FRONTEND_PORT || 3001}`;
}

/**
 * Get the backend URL from environment variables
 * @returns {string} The backend URL
 */
function getBackendUrl() {
  return process.env.REACT_APP_BACKEND_URL || `http://localhost:${process.env.REACT_APP_BACKEND_PORT || 8001}`;
}

/**
 * Navigate to a specific page
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {string} pageName - Name of the page to navigate to
 */
async function navigateToPage(page, pageName) {
  await page.getByText(pageName).click();
  await page.waitForLoadState('networkidle');
  await page.getByRole('heading', { name: pageName, level: 1 }).waitFor();
}

/**
 * Check if an element is visible and enabled
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {string} selector - CSS selector
 */
async function isElementVisibleAndEnabled(page, selector) {
  const element = page.locator(selector);
  await expect(element).toBeVisible();
  await expect(element).toBeEnabled();
  return element;
}

/**
 * Take a screenshot for debugging
 * @param {import('@playwright/test').Page} page - Playwright page object
 * @param {string} name - Name for the screenshot
 */
async function takeDebugScreenshot(page, name) {
  await page.screenshot({ 
    path: `tests/screenshots/${name}-${Date.now()}.png`,
    fullPage: true 
  });
}

module.exports = {
  login,
  fillDemographicsForm,
  fillInsuranceForm,
  completePatientIntakeFlow,
  waitForAppLoad,
  navigateToPage,
  isElementVisibleAndEnabled,
  takeDebugScreenshot,
  getFrontendUrl,
  getBackendUrl
};
