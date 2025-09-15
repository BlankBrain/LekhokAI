#!/usr/bin/env node
/**
 * Frontend Performance Testing Suite
 * Tests Next.js application performance using Playwright
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

class FrontendPerformanceTest {
    constructor() {
        this.baseUrl = 'http://localhost:3000';
        this.results = [];
    }

    async measurePageLoad(page, url, pageName) {
        console.log(`Testing ${pageName} (${url})`);
        
        const startTime = Date.now();
        
        try {
            // Navigate and wait for load
            await page.goto(url, { 
                waitUntil: 'networkidle',
                timeout: 30000 
            });
            
            const loadTime = Date.now() - startTime;
            
            // Get Core Web Vitals
            const metrics = await page.evaluate(() => {
                return new Promise((resolve) => {
                    const observer = new PerformanceObserver((list) => {
                        const entries = list.getEntries();
                        const metrics = {};
                        
                        entries.forEach((entry) => {
                            if (entry.entryType === 'navigation') {
                                metrics.domContentLoaded = entry.domContentLoadedEventEnd - entry.domContentLoadedEventStart;
                                metrics.loadComplete = entry.loadEventEnd - entry.loadEventStart;
                                metrics.firstPaint = entry.fetchStart;
                            }
                            
                            if (entry.entryType === 'paint') {
                                if (entry.name === 'first-contentful-paint') {
                                    metrics.firstContentfulPaint = entry.startTime;
                                }
                                if (entry.name === 'first-paint') {
                                    metrics.firstPaint = entry.startTime;
                                }
                            }
                            
                            if (entry.entryType === 'largest-contentful-paint') {
                                metrics.largestContentfulPaint = entry.startTime;
                            }
                        });
                        
                        resolve(metrics);
                    });
                    
                    observer.observe({ entryTypes: ['navigation', 'paint', 'largest-contentful-paint'] });
                    
                    // Fallback timeout
                    setTimeout(() => resolve({}), 5000);
                });
            });
            
            // Get bundle size information
            const resourceSizes = await page.evaluate(() => {
                const resources = performance.getEntriesByType('resource');
                let totalSize = 0;
                let jsSize = 0;
                let cssSize = 0;
                
                resources.forEach(resource => {
                    if (resource.transferSize) {
                        totalSize += resource.transferSize;
                        
                        if (resource.name.includes('.js')) {
                            jsSize += resource.transferSize;
                        }
                        if (resource.name.includes('.css')) {
                            cssSize += resource.transferSize;
                        }
                    }
                });
                
                return {
                    total: totalSize,
                    javascript: jsSize,
                    css: cssSize,
                    resourceCount: resources.length
                };
            });
            
            const result = {
                page: pageName,
                url: url,
                loadTime: loadTime,
                success: true,
                metrics: metrics,
                resourceSizes: resourceSizes,
                timestamp: new Date().toISOString()
            };
            
            this.results.push(result);
            
            console.log(`✅ ${pageName}: ${loadTime}ms`);
            return result;
            
        } catch (error) {
            const result = {
                page: pageName,
                url: url,
                loadTime: Date.now() - startTime,
                success: false,
                error: error.message,
                timestamp: new Date().toISOString()
            };
            
            this.results.push(result);
            console.log(`❌ ${pageName}: ${error.message}`);
            return result;
        }
    }

    async measureUserInteraction(page, url, pageName) {
        console.log(`Testing user interactions on ${pageName}`);
        
        try {
            await page.goto(url, { 
                waitUntil: 'networkidle',
                timeout: 30000 
            });
            
            // Measure time to interactive
            const interactionStart = Date.now();
            
            // Try to click on interactive elements
            const clickableElements = await page.$$('[data-testid], button, a[href], input');
            
            if (clickableElements.length > 0) {
                const element = clickableElements[0];
                await element.click();
                const interactionTime = Date.now() - interactionStart;
                
                console.log(`✅ Interaction time: ${interactionTime}ms`);
                return { interactionTime, success: true };
            }
            
            return { interactionTime: 0, success: false, reason: 'No clickable elements found' };
            
        } catch (error) {
            console.log(`❌ Interaction test failed: ${error.message}`);
            return { success: false, error: error.message };
        }
    }

    async testPageBundle(page, url) {
        try {
            await page.goto(url, { waitUntil: 'networkidle' });
            
            // Get detailed resource information
            const resources = await page.evaluate(() => {
                const resources = performance.getEntriesByType('resource');
                return resources.map(r => ({
                    name: r.name,
                    size: r.transferSize || 0,
                    type: r.initiatorType,
                    duration: r.duration
                })).filter(r => r.name.includes('localhost:3000'));
            });
            
            const jsResources = resources.filter(r => r.name.includes('.js'));
            const cssResources = resources.filter(r => r.name.includes('.css'));
            
            return {
                totalResources: resources.length,
                jsFiles: jsResources.length,
                cssFiles: cssResources.length,
                totalSize: resources.reduce((sum, r) => sum + r.size, 0),
                jsSize: jsResources.reduce((sum, r) => sum + r.size, 0),
                cssSize: cssResources.reduce((sum, r) => sum + r.size, 0)
            };
            
        } catch (error) {
            return { error: error.message };
        }
    }

    async runMemoryTest(page, url) {
        try {
            await page.goto(url, { waitUntil: 'networkidle' });
            
            // Get memory usage
            const memoryInfo = await page.evaluate(() => {
                if (performance.memory) {
                    return {
                        usedJSHeapSize: performance.memory.usedJSHeapSize,
                        totalJSHeapSize: performance.memory.totalJSHeapSize,
                        jsHeapSizeLimit: performance.memory.jsHeapSizeLimit
                    };
                }
                return null;
            });
            
            return memoryInfo;
            
        } catch (error) {
            return { error: error.message };
        }
    }

    async runPerformanceAudit() {
        console.log('🚀 Starting Frontend Performance Testing Suite');
        
        const browser = await chromium.launch({ 
            headless: true,
            args: ['--no-sandbox', '--disable-dev-shm-usage']
        });
        
        const context = await browser.newContext({
            viewport: { width: 1920, height: 1080 }
        });
        
        const page = await context.newPage();
        
        // Enable performance monitoring
        await page.addInitScript(() => {
            window.performance.mark('test-start');
        });
        
        // Test different pages
        const pagesToTest = [
            { url: `${this.baseUrl}/`, name: 'Home Page' },
            { url: `${this.baseUrl}/auth`, name: 'Auth Page' },
            { url: `${this.baseUrl}/generate`, name: 'Generate Page' },
            { url: `${this.baseUrl}/characters`, name: 'Characters Page' },
            { url: `${this.baseUrl}/history`, name: 'History Page' }
        ];
        
        // Performance test results
        const performanceResults = {
            timestamp: new Date().toISOString(),
            testDuration: 0,
            pages: {},
            summary: {},
            recommendations: []
        };
        
        const testStart = Date.now();
        
        for (const testPage of pagesToTest) {
            console.log(`\n📊 Testing: ${testPage.name}`);
            
            // Page load performance
            const loadResult = await this.measurePageLoad(page, testPage.url, testPage.name);
            
            // Bundle analysis
            const bundleResult = await this.testPageBundle(page, testPage.url);
            
            // Memory usage
            const memoryResult = await this.runMemoryTest(page, testPage.url);
            
            // User interaction test
            const interactionResult = await this.measureUserInteraction(page, testPage.url, testPage.name);
            
            performanceResults.pages[testPage.name] = {
                load: loadResult,
                bundle: bundleResult,
                memory: memoryResult,
                interaction: interactionResult
            };
            
            // Brief pause between tests
            await page.waitForTimeout(1000);
        }
        
        performanceResults.testDuration = Date.now() - testStart;
        
        // Generate summary
        const successfulTests = this.results.filter(r => r.success);
        const failedTests = this.results.filter(r => !r.success);
        
        if (successfulTests.length > 0) {
            const loadTimes = successfulTests.map(r => r.loadTime);
            performanceResults.summary = {
                totalTests: this.results.length,
                successfulTests: successfulTests.length,
                failedTests: failedTests.length,
                averageLoadTime: loadTimes.reduce((sum, t) => sum + t, 0) / loadTimes.length,
                fastestPage: Math.min(...loadTimes),
                slowestPage: Math.max(...loadTimes)
            };
        }
        
        // Generate recommendations
        if (performanceResults.summary.averageLoadTime > 2000) {
            performanceResults.recommendations.push('Consider optimizing bundle size - average load time exceeds 2s');
        }
        
        if (failedTests.length > 0) {
            performanceResults.recommendations.push(`${failedTests.length} pages failed to load - investigate routing or build issues`);
        }
        
        await browser.close();
        
        // Save results
        const reportPath = path.join(__dirname, 'frontend_performance_report.json');
        fs.writeFileSync(reportPath, JSON.stringify(performanceResults, null, 2));
        
        console.log('\n📋 Frontend Performance Report:');
        console.log(`Total Tests: ${performanceResults.summary.totalTests || 0}`);
        console.log(`Successful: ${performanceResults.summary.successfulTests || 0}`);
        console.log(`Failed: ${performanceResults.summary.failedTests || 0}`);
        console.log(`Average Load Time: ${performanceResults.summary.averageLoadTime?.toFixed(0) || 'N/A'}ms`);
        console.log(`Report saved to: ${reportPath}`);
        
        if (performanceResults.recommendations.length > 0) {
            console.log('\n💡 Recommendations:');
            performanceResults.recommendations.forEach(rec => {
                console.log(`  - ${rec}`);
            });
        }
        
        return performanceResults;
    }
}

// Run the test if called directly
if (require.main === module) {
    const tester = new FrontendPerformanceTest();
    tester.runPerformanceAudit()
        .then(() => {
            console.log('\n✅ Frontend performance testing completed');
            process.exit(0);
        })
        .catch((error) => {
            console.error('❌ Frontend performance testing failed:', error);
            process.exit(1);
        });
}

module.exports = FrontendPerformanceTest;