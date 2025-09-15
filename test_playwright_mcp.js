/**
 * Playwright MCP Test File
 * This file tests the Playwright MCP installation
 */

const { test, expect } = require('@playwright/test');

test.describe('Playwright MCP Installation Test', () => {
  test('Navigate to example site and verify title', async ({ page }) => {
    // Navigate to the example site
    await page.goto('https://example.com');
    
    // Verify the page title
    await expect(page).toHaveTitle(/Example Domain/);
    
    // Take a screenshot for verification
    await page.screenshot({ path: 'test-screenshot.png' });
    
    console.log('✅ Playwright MCP is working correctly!');
  });

  test('Test form interaction', async ({ page }) => {
    // Navigate to a test form site
    await page.goto('https://the-internet.herokuapp.com/login');
    
    // Fill in the username field
    await page.fill('#username', 'tomsmith');
    
    // Fill in the password field
    await page.fill('#password', 'SuperSecretPassword!');
    
    // Click the login button
    await page.click('button[type="submit"]');
    
    // Verify successful login
    const successMessage = await page.locator('.flash.success');
    await expect(successMessage).toContainText('You logged into a secure area!');
    
    console.log('✅ Form interaction test passed!');
  });
});