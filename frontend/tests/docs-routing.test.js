/**
 * Test to verify Docusaurus loads correctly on /docs routes
 * This ensures the docs site is fully functional with React hydration,
 * client-side routing, and all Docusaurus features.
 */

const { chromium } = require('playwright');

describe('Docusaurus Routing', () => {
  let browser;
  let page;
  const BASE_URL = process.env.BASE_URL || 'http://localhost:3000';

  beforeAll(async () => {
    browser = await chromium.launch({ headless: true });
  });

  afterAll(async () => {
    await browser.close();
  });

  beforeEach(async () => {
    page = await browser.newPage();
  });

  afterEach(async () => {
    await page.close();
  });

  test('Docs homepage loads with custom TurtleRCM content', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Check for Docusaurus mounting point
    const docusaurusDiv = await page.$('#__docusaurus');
    expect(docusaurusDiv).not.toBeNull();
    
    // Check for custom content
    const heading = await page.textContent('h1');
    expect(heading).toContain('Turtle RCM');
    
    const problemsSection = await page.textContent('body');
    expect(problemsSection).toContain('Problems We Solve');
    expect(problemsSection).toContain('Documentation Overload');
  });

  test('Docusaurus React app hydrates successfully', async () => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Wait for Docusaurus to hydrate
    await page.waitForSelector('[data-has-hydrated="true"]', { timeout: 5000 });
    
    // Check for no React errors
    expect(errors).toHaveLength(0);
  });

  test('Main React app does not interfere with docs', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Main app's root div should NOT exist on docs pages
    const mainAppRoot = await page.$('#root');
    expect(mainAppRoot).toBeNull();
    
    // Docusaurus div should exist
    const docusaurusRoot = await page.$('#__docusaurus');
    expect(docusaurusRoot).not.toBeNull();
  });

  test('Docusaurus client-side navigation works', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Click a link to a doc page
    await page.click('a[href*="/docs/getting-started"]');
    
    // Wait for navigation
    await page.waitForURL('**/docs/getting-started', { timeout: 5000 });
    
    // Verify we're on the new page without full page reload
    const content = await page.textContent('body');
    expect(content).toContain('Getting Started');
  });

  test('Back to App button works', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Find and click Back to App button
    const backButton = await page.$('a:has-text("Back to App")');
    expect(backButton).not.toBeNull();
    
    // Verify it points to home
    const href = await backButton.getAttribute('href');
    expect(href).toBe('/');
  });

  test('Theme toggle works (dark/light mode)', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Check initial theme
    const html = await page.$('html');
    const initialTheme = await html.getAttribute('data-theme');
    
    // Click theme toggle
    await page.click('button[title*="Switch between dark and light mode"]');
    
    // Wait for theme change
    await page.waitForTimeout(500);
    
    // Verify theme changed
    const newTheme = await html.getAttribute('data-theme');
    expect(newTheme).not.toBe(initialTheme);
  });

  test('Search functionality is available', async () => {
    await page.goto(`${BASE_URL}/docs/`, { waitUntil: 'networkidle' });
    
    // Look for search box (Docusaurus has built-in search)
    const searchBox = await page.$('.searchBox_ZlJk, [placeholder*="Search"]');
    // Search might not be configured, but the element should exist
    expect(searchBox).not.toBeNull();
  });

  test('Documentation pages load correctly', async () => {
    const docPages = [
      '/docs/docs/getting-started',
      '/docs/docs/security',
      '/docs/docs/faq',
    ];

    for (const path of docPages) {
      await page.goto(`${BASE_URL}${path}`, { waitUntil: 'networkidle' });
      
      // Verify Docusaurus is loaded
      const docusaurusDiv = await page.$('#__docusaurus');
      expect(docusaurusDiv).not.toBeNull();
      
      // Verify no errors
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      expect(errors).toHaveLength(0);
    }
  });
});

