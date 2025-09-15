#!/usr/bin/env python3
"""
Comprehensive test runner for Generate Captions feature - Phase 4: Testing & Quality Assurance
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path

def print_header(title):
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def print_section(title):
    print(f"\n{'-'*40}")
    print(f" {title}")
    print(f"{'-'*40}")

def run_backend_tests():
    """Run backend tests with pytest."""
    print_section("Running Backend Tests")
    
    if not Path('test_caption_generation.py').exists():
        print("✗ Backend test file not found")
        return False
    
    cmd = [
        'python', '-m', 'pytest', 
        'test_caption_generation.py',
        '-v', '--tb=short'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print("✓ Backend tests passed")
            return True
        else:
            print("✗ Backend tests failed")
            print(result.stdout)
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print("✗ Backend tests timed out")
        return False
    except Exception as e:
        print(f"✗ Error running backend tests: {e}")
        return False

def run_frontend_tests():
    """Run frontend tests with Jest."""
    print_section("Running Frontend Tests")
    
    ui_path = Path('ui')
    if not ui_path.exists():
        print("✗ UI directory not found")
        return False
    
    test_file = ui_path / '__tests__' / 'generate-caption.test.tsx'
    if not test_file.exists():
        print("✗ Frontend test file not found")
        return False
    
    try:
        # Check if npm test script exists
        result = subprocess.run(
            ['npm', 'test', '--', '--watchAll=false', '--passWithNoTests'],
            cwd=ui_path,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            print("✓ Frontend tests passed")
            return True
        else:
            print("✗ Frontend tests failed")
            print(result.stdout)
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print("✗ Frontend tests timed out")
        return False
    except Exception as e:
        print(f"✗ Error running frontend tests: {e}")
        return False

def check_api_endpoints():
    """Check if API endpoints are accessible."""
    print_section("Checking API Endpoints")
    
    try:
        import requests
        
        endpoints = [
            ('http://localhost:8000/health', 'Health check'),
            ('http://localhost:8000/settings/caption-generation', 'Caption settings'),
        ]
        
        all_good = True
        for url, name in endpoints:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code in [200, 401]:  # 401 is OK for protected endpoints
                    print(f"✓ {name}: {response.status_code}")
                else:
                    print(f"✗ {name}: {response.status_code}")
                    all_good = False
            except Exception as e:
                print(f"✗ {name}: {e}")
                all_good = False
        
        return all_good
    except ImportError:
        print("⚠ requests library not available for API testing")
        return True

def check_file_structure():
    """Check if all required files exist."""
    print_section("Checking File Structure")
    
    required_files = [
        'llm_handler.py',
        'main_agent.py', 
        'api_server.py',
        'agent_config.yaml',
        'ui/app/generate-caption/page.tsx',
        'ui/components/nav.tsx',
    ]
    
    all_good = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path}")
            all_good = False
    
    return all_good

def main():
    """Main test runner."""
    print_header("Generate Captions Feature - Test Suite")
    
    start_time = time.time()
    results = []
    
    # Check file structure
    results.append(check_file_structure())
    
    # Run backend tests
    results.append(run_backend_tests())
    
    # Run frontend tests
    results.append(run_frontend_tests())
    
    # Check API endpoints
    results.append(check_api_endpoints())
    
    # Summary
    end_time = time.time()
    duration = end_time - start_time
    
    print_header("Test Summary")
    passed = sum(results)
    total = len(results)
    
    print(f"Tests passed: {passed}/{total}")
    print(f"Execution time: {duration:.2f} seconds")
    
    if passed == total:
        print("\n🎉 All tests passed! Generate Captions feature is ready.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 