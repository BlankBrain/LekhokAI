#!/usr/bin/env python3
"""
Final Authentication Test Suite for KarigorAI
Tests all authentication scenarios to ensure everything works correctly.
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3001"

def test_authentication():
    print("\n" + "="*60)
    print("KARIGORAI AUTHENTICATION TEST SUITE")
    print("="*60)
    
    results = []
    
    # Test 1: Login with correct credentials
    print("\n1. Testing login with correct credentials...")
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={"email": "testuser@karigorai.com", "password": "TestPassword123!"},
            headers={"Origin": FRONTEND_URL}
        )
        if response.status_code == 200:
            data = response.json()
            session_token = data.get("session_token")
            print(f"   ✅ SUCCESS - Got session token: {session_token[:20]}...")
            results.append(("Login with correct credentials", "PASS", session_token))
        else:
            print(f"   ❌ FAILED - Status: {response.status_code}, Error: {response.text}")
            results.append(("Login with correct credentials", "FAIL", None))
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        results.append(("Login with correct credentials", "ERROR", None))
    
    # Test 2: Login with wrong password
    print("\n2. Testing login with wrong password...")
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={"email": "testuser@karigorai.com", "password": "WrongPassword"},
            headers={"Origin": FRONTEND_URL}
        )
        if response.status_code == 401:
            print(f"   ✅ SUCCESS - Correctly rejected with 401")
            results.append(("Login with wrong password", "PASS", None))
        else:
            print(f"   ❌ FAILED - Expected 401, got {response.status_code}")
            results.append(("Login with wrong password", "FAIL", None))
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        results.append(("Login with wrong password", "ERROR", None))
    
    # Test 3: Test profile endpoint with token
    if results[0][2]:  # If we got a token from test 1
        print("\n3. Testing profile endpoint with token...")
        try:
            response = requests.get(
                f"{API_BASE}/auth/profile",
                headers={
                    "Authorization": f"Bearer {results[0][2]}",
                    "Origin": FRONTEND_URL
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ SUCCESS - Got user profile: {data.get('user', {}).get('email')}")
                results.append(("Profile with token", "PASS", None))
            else:
                print(f"   ❌ FAILED - Status: {response.status_code}")
                results.append(("Profile with token", "FAIL", None))
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            results.append(("Profile with token", "ERROR", None))
    
    # Test 4: Test admin login
    print("\n4. Testing admin login...")
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={"email": "admin@karigorai.com", "password": "AdminPassword123!"},
            headers={"Origin": FRONTEND_URL}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS - Admin logged in: {data.get('user', {}).get('role')}")
            results.append(("Admin login", "PASS", None))
        else:
            print(f"   ❌ FAILED - Status: {response.status_code}")
            results.append(("Admin login", "FAIL", None))
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        results.append(("Admin login", "ERROR", None))
    
    # Test 5: CORS headers
    print("\n5. Testing CORS configuration...")
    try:
        response = requests.options(
            f"{API_BASE}/auth/login",
            headers={"Origin": FRONTEND_URL}
        )
        cors_headers = {
            "allow-origin": response.headers.get("access-control-allow-origin"),
            "allow-credentials": response.headers.get("access-control-allow-credentials"),
            "allow-methods": response.headers.get("access-control-allow-methods")
        }
        if cors_headers["allow-credentials"] == "true":
            print(f"   ✅ SUCCESS - CORS properly configured")
            print(f"      Allow-Origin: {cors_headers['allow-origin']}")
            print(f"      Allow-Credentials: {cors_headers['allow-credentials']}")
            results.append(("CORS configuration", "PASS", None))
        else:
            print(f"   ❌ FAILED - CORS misconfigured: {cors_headers}")
            results.append(("CORS configuration", "FAIL", None))
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        results.append(("CORS configuration", "ERROR", None))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, status, _ in results if status == "PASS")
    failed = sum(1 for _, status, _ in results if status == "FAIL")
    errors = sum(1 for _, status, _ in results if status == "ERROR")
    
    for test_name, status, _ in results:
        icon = "✅" if status == "PASS" else "❌"
        print(f"{icon} {test_name}: {status}")
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")
    
    if failed == 0 and errors == 0:
        print("\n🎉 ALL TESTS PASSED! Authentication is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Please review the issues above.")
    
    return passed == len(results)

if __name__ == "__main__":
    # Give server time to be ready
    time.sleep(2)
    
    success = test_authentication()
    
    print("\n" + "="*60)
    print("BROWSER TESTING INSTRUCTIONS")
    print("="*60)
    print("""
To test from the browser:
1. Open http://localhost:3001/auth
2. Try logging in with:
   - Email: testuser@karigorai.com
   - Password: TestPassword123!
   
3. You should be redirected to /generate after successful login

4. To test from browser console, run:
   fetch('http://localhost:8000/auth/login', {
     method: 'POST',
     headers: {'Content-Type': 'application/json'},
     credentials: 'include',
     body: JSON.stringify({
       email: 'testuser@karigorai.com',
       password: 'TestPassword123!'
     })
   }).then(r => r.json()).then(console.log)
""")
    
    exit(0 if success else 1)