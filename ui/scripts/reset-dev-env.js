#!/usr/bin/env node

/**
 * Development Environment Reset Script
 * 
 * This script helps fix ChunkLoadError and other development issues by:
 * - Clearing all Next.js build and cache files
 * - Clearing npm cache
 * - Reinstalling dependencies
 * - Resetting development environment
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

console.log('🔧 KarigorAI Development Environment Reset');
console.log('==========================================\n');

function runCommand(command, description) {
  try {
    console.log(`📦 ${description}...`);
    execSync(command, { stdio: 'inherit', cwd: __dirname + '/..' });
    console.log(`✅ ${description} completed\n`);
  } catch (error) {
    console.error(`❌ ${description} failed:`, error.message);
    process.exit(1);
  }
}

function removeDirectory(dirPath, description) {
  try {
    if (fs.existsSync(dirPath)) {
      console.log(`🗑️  ${description}...`);
      fs.rmSync(dirPath, { recursive: true, force: true });
      console.log(`✅ ${description} completed\n`);
    } else {
      console.log(`ℹ️  ${description} - directory doesn't exist, skipping\n`);
    }
  } catch (error) {
    console.error(`❌ ${description} failed:`, error.message);
  }
}

async function main() {
  console.log('This script will fix common development issues including ChunkLoadError.\n');
  
  // Step 1: Remove Next.js build directories and cache
  const nextBuildPath = path.join(__dirname, '..', '.next');
  const swcCachePath = path.join(__dirname, '..', '.swc');
  const nodeCachePath = path.join(__dirname, '..', 'node_modules', '.cache');
  
  removeDirectory(nextBuildPath, 'Removing Next.js build directory (.next)');
  removeDirectory(swcCachePath, 'Removing SWC cache directory (.swc)');
  removeDirectory(nodeCachePath, 'Removing Node modules cache (node_modules/.cache)');
  
  // Step 2: Clear npm cache
  runCommand('npm cache clean --force', 'Clearing npm cache');
  
  // Step 3: Clear system caches (if on macOS/Linux)
  if (process.platform === 'darwin' || process.platform === 'linux') {
    try {
      runCommand('rm -rf /tmp/next-*', 'Clearing temporary Next.js files');
    } catch (error) {
      console.log('ℹ️  No temporary Next.js files to clear\n');
    }
  }
  
  // Step 4: Reinstall dependencies
  console.log('📦 Reinstalling dependencies...');
  console.log('This may take a few minutes...\n');
  runCommand('npm ci', 'Installing fresh dependencies');
  
  // Step 5: Verify installation
  runCommand('npm audit fix', 'Fixing dependency vulnerabilities');
  
  // Step 6: Create development environment info
  const envInfoPath = path.join(__dirname, '..', '.dev-env-reset');
  const resetInfo = {
    resetDate: new Date().toISOString(),
    nodeVersion: process.version,
    npmVersion: execSync('npm --version', { encoding: 'utf8' }).trim(),
    platform: process.platform,
    resetReason: 'ChunkLoadError development environment reset'
  };
  
  fs.writeFileSync(envInfoPath, JSON.stringify(resetInfo, null, 2));
  
  console.log('🎉 Development Environment Reset Complete!');
  console.log('==========================================');
  console.log('');
  console.log('✨ Your development environment has been reset.');
  console.log('🚀 You can now run "npm run dev" to start the development server.');
  console.log('');
  console.log('If you continue to experience ChunkLoadError issues:');
  console.log('1. Try clearing your browser cache');
  console.log('2. Use an incognito/private browser window');
  console.log('3. Check your network connection');
  console.log('4. Restart your development server');
  console.log('');
  console.log('Reset completed at:', new Date().toLocaleString());
}

main().catch(console.error);