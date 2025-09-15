// playwright.config.js
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  // Test directory
  testDir: './',
  
  // Test match pattern
  testMatch: ['**/test_playwright_mcp.js', '**/karigorai_e2e_test.js'],
  
  // Timeout for each test
  timeout: 30000,
  
  // Reporter to use
  reporter: 'list',
  
  // Shared settings for all projects
  use: {
    // Base URL for testing
    baseURL: 'https://example.com',
    
    // Collect trace when retrying the failed test
    trace: 'on-first-retry',
    
    // Screenshot on failure
    screenshot: 'only-on-failure',
    
    // Video on failure
    video: 'retain-on-failure',
  },

  // Configure projects for major browsers
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
  ],
});