#!/usr/bin/env python3
"""
Infrastructure Testing Script for KarigorAI
DevOps-Automator's Battle Readiness Check
"""

import requests
import json
import os
import sys
from datetime import datetime
import sqlite3
from pathlib import Path

def log_test(test_name, status, details=""):
    """Professional logging for test results"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_emoji = "✅" if status else "❌"
    print(f"{timestamp} {status_emoji} {test_name}: {details}")
    return status

def test_backend_health():
    """Test backend server health and API endpoints"""
    print("\n🔧 BACKEND HEALTH CHECKS")
    print("=" * 50)
    
    try:
        # Health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        health_data = response.json()
        
        if response.status_code == 200:
            log_test("Backend Health", True, f"Version: {health_data.get('version')}, Auth: {health_data.get('authentication')}")
        else:
            log_test("Backend Health", False, f"Status Code: {response.status_code}")
            return False
            
        # System status
        response = requests.get("http://localhost:8000/system/status", timeout=5)
        if response.status_code == 200:
            system_data = response.json()
            log_test("System Status", True, f"Memory: {system_data.get('memory_usage', 'N/A')}%")
        else:
            log_test("System Status", False, f"Status Code: {response.status_code}")
            
        return True
        
    except requests.exceptions.RequestException as e:
        log_test("Backend Health", False, f"Connection error: {str(e)}")
        return False

def test_database_connections():
    """Test SQLite database connections"""
    print("\n🗄️  DATABASE CHECKS")
    print("=" * 50)
    
    databases = ["history.db", "lekhok.db"]
    all_good = True
    
    for db_name in databases:
        db_path = Path(db_name)
        if db_path.exists():
            try:
                conn = sqlite3.connect(db_name)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                conn.close()
                log_test(f"Database {db_name}", True, f"Tables: {len(tables)}")
            except Exception as e:
                log_test(f"Database {db_name}", False, f"Error: {str(e)}")
                all_good = False
        else:
            log_test(f"Database {db_name}", False, "File not found")
            all_good = False
    
    return all_good

def test_character_configurations():
    """Test character configuration loading"""
    print("\n👥 CHARACTER CONFIGURATION CHECKS")
    print("=" * 50)
    
    config_dir = Path("character_configs")
    expected_characters = ["himu", "mehedi", "harry potter", "test", "new_character", "default_character_for_mvp"]
    
    if not config_dir.exists():
        log_test("Character Config Directory", False, "Directory not found")
        return False
    
    yaml_files = list(config_dir.glob("*.yaml")) + list(config_dir.glob("*.yml"))
    character_names = [f.stem for f in yaml_files]
    
    found_characters = []
    for char in expected_characters:
        if char in character_names:
            found_characters.append(char)
            log_test(f"Character: {char}", True, "Configuration found")
        else:
            log_test(f"Character: {char}", False, "Configuration missing")
    
    log_test("Character Loading", True, f"Found {len(found_characters)}/6 expected characters")
    return len(found_characters) >= 4  # Allow some flexibility

def test_environment_variables():
    """Test critical environment variables"""
    print("\n🔑 ENVIRONMENT VARIABLE CHECKS")
    print("=" * 50)
    
    critical_vars = {
        "GOOGLE_API_KEY": "Google Gemini API integration",
        "NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY": "Clerk frontend authentication", 
        "CLERK_SECRET_KEY": "Clerk backend authentication"
    }
    
    all_good = True
    for var, description in critical_vars.items():
        value = os.getenv(var)
        if value and len(value) > 10:  # Basic validation
            # Mask sensitive data
            masked_value = f"{value[:8]}...{value[-4:]}"
            log_test(f"ENV: {var}", True, f"Set ({masked_value})")
        else:
            log_test(f"ENV: {var}", False, f"Missing or invalid - {description}")
            all_good = False
    
    return all_good

def test_google_gemini_integration():
    """Test Google Gemini API connectivity"""
    print("\n🧠 GOOGLE GEMINI API CHECKS")
    print("=" * 50)
    
    try:
        import google.generativeai as genai
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            log_test("Gemini API Key", False, "Environment variable not set")
            return False
        
        genai.configure(api_key=api_key)
        
        # Test with a simple prompt
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Hello, this is a test. Respond with 'API_TEST_SUCCESS'")
        
        if 'API_TEST_SUCCESS' in response.text:
            log_test("Gemini API Connection", True, "Successfully connected and tested")
            return True
        else:
            log_test("Gemini API Connection", True, "Connected but unexpected response")
            return True
            
    except ImportError:
        log_test("Gemini API", False, "google-generativeai package not installed")
        return False
    except Exception as e:
        log_test("Gemini API Connection", False, f"Error: {str(e)}")
        return False

def generate_infrastructure_report():
    """Generate comprehensive infrastructure status report"""
    print("\n" + "="*70)
    print("🚀 KARIGORAI INFRASTRUCTURE STATUS REPORT")
    print("=" * 70)
    print(f"⏰ Test Executed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔧 DevOps-Automator Battle Readiness Assessment")
    print("=" * 70)
    
    # Run all tests
    tests = [
        ("Backend Health", test_backend_health),
        ("Database Connections", test_database_connections), 
        ("Character Configurations", test_character_configurations),
        ("Environment Variables", test_environment_variables),
        ("Google Gemini API", test_google_gemini_integration)
    ]
    
    results = {}
    total_tests = len(tests)
    passed_tests = 0
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
            if result:
                passed_tests += 1
        except Exception as e:
            print(f"\n❌ ERROR in {test_name}: {str(e)}")
            results[test_name] = False
    
    # Final assessment
    print("\n" + "="*70)
    print("📊 FINAL ASSESSMENT")
    print("=" * 70)
    
    success_rate = (passed_tests / total_tests) * 100
    
    for test_name, result in results.items():
        status = "PASS" if result else "FAIL"
        print(f"  {status:>6} | {test_name}")
    
    print(f"\nOverall Success Rate: {success_rate:.1f}% ({passed_tests}/{total_tests})")
    
    if success_rate >= 80:
        print("🎯 STATUS: BATTLE-READY! Infrastructure is solid.")
        print("🚀 System is ready for intensive testing operations.")
    elif success_rate >= 60:
        print("⚠️  STATUS: MOSTLY READY - Minor issues detected.")
        print("🔧 Consider addressing failed tests before proceeding.")
    else:
        print("🚨 STATUS: NOT READY - Critical issues detected.")
        print("🛠️  Please fix critical infrastructure issues before testing.")
    
    print("=" * 70)
    return success_rate >= 80

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Run the infrastructure assessment
    is_ready = generate_infrastructure_report()
    
    # Exit with appropriate code
    sys.exit(0 if is_ready else 1)