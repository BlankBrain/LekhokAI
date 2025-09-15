# Playwright MCP Setup Guide

## Installation Complete ✅

Playwright MCP has been successfully installed and configured for end-to-end web testing.

## What is Playwright MCP?

Playwright MCP (Model Context Protocol) is Microsoft's official browser automation tool that integrates with Claude Code. It provides:

- **Natural Language Commands**: Write tests in plain English
- **Full Browser Automation**: Supports Chromium, Firefox, and WebKit
- **Visual & Headless Testing**: Run with or without visible browser windows
- **25+ Built-in Tools**: Navigation, interaction, screenshots, and test generation
- **API Testing Support**: Handle HTTP requests and responses

## Installation Steps Performed

1. **Added Playwright MCP to Claude Code**:
   ```bash
   claude mcp add playwright npx '@playwright/mcp@latest'
   ```

2. **Installed Playwright Test Package**:
   ```bash
   npm install @playwright/test --save-dev
   ```

3. **Installed Browser Drivers**:
   ```bash
   npx playwright install
   ```
   - Chromium 140.0.7339.16
   - Firefox 141.0
   - WebKit 26.0

## How to Use Playwright MCP

### With Claude Code (Natural Language)

You can now use natural language commands in Claude Code:

```
"Navigate to example.com and click the login button"
"Fill the username field with 'testuser' and password with 'password123'"
"Take a screenshot and save it as 'test-result.png'"
```

### With Test Scripts

Run the test example:
```bash
npx playwright test test_playwright_mcp.js
```

Run with specific browser:
```bash
npx playwright test --project=chromium
npx playwright test --project=firefox
npx playwright test --project=webkit
```

Run in headed mode (see browser):
```bash
npx playwright test --headed
```

## Available MCP Tools

When using Claude Code, type `/mcp` to see all available Playwright tools:

1. `browser_navigate` - Navigate to URLs
2. `browser_click` - Click elements
3. `browser_type` - Type text into fields
4. `browser_take_screenshot` - Capture screenshots
5. `browser_wait_for` - Wait for elements
6. `browser_select_option` - Select dropdown options
7. `browser_file_upload` - Upload files
8. `browser_console_messages` - Read console output
9. `browser_network_requests` - Monitor network activity
10. `browser_generate_playwright_test` - Generate test code
... and 15+ more tools

## Test File Locations

- **Test Script**: `/test_playwright_mcp.js`
- **Configuration**: `/playwright.config.js`
- **Package.json**: Updated with @playwright/test dependency

## Benefits for Your Project

1. **End-to-End Testing**: Test your KarigorAI UI and API together
2. **Cross-Browser Testing**: Ensure compatibility across all browsers
3. **Visual Regression Testing**: Catch UI changes automatically
4. **Form Testing**: Test story generation and character selection flows
5. **API Integration Testing**: Verify API responses during UI interactions

## Next Steps

1. Create tests for your specific application features
2. Integrate with your CI/CD pipeline
3. Set up visual regression testing
4. Add tests for critical user journeys

## Example Test for KarigorAI

```javascript
test('Generate story with character', async ({ page }) => {
  await page.goto('http://localhost:3000/generate');
  await page.selectOption('#character-select', 'himu');
  await page.fill('#story-idea', 'A day at the beach');
  await page.click('button:has-text("Generate")');
  await page.waitForSelector('.story-output');
  const story = await page.textContent('.story-output');
  expect(story).toContain('beach');
});
```

## Troubleshooting

If you encounter issues:
1. Ensure all browsers are installed: `npx playwright install`
2. Check Claude configuration: `~/.claude.json`
3. Verify MCP is loaded: Type `/mcp` in Claude Code
4. Update Playwright: `npm update @playwright/test`

## Resources

- [Playwright Documentation](https://playwright.dev)
- [Playwright MCP GitHub](https://github.com/microsoft/playwright-mcp)
- [Claude MCP Documentation](https://modelcontextprotocol.io)