#!/usr/bin/env python3
"""
Test script for character creation limits functionality
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8000"

def test_character_limits():
    """Test the character limits API endpoint"""
    print("🧪 Testing Character Creation Limits API")
    print("=" * 50)
    
    # Test the character limits endpoint without authentication
    print("\n1. Testing character limits endpoint without auth...")
    try:
        response = requests.get(f"{BASE_URL}/user/character-limits")
        print(f"Status: {response.status_code}")
        if response.status_code == 401:
            print("✅ Correctly requires authentication")
        else:
            print(f"❌ Unexpected response: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test with super admin credentials
    print("\n2. Testing with super admin credentials...")
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "technoagrobd@gmail.com",
            "password": "admin123"
        })
        
        if login_response.status_code == 200:
            session_token = login_response.json()["session_token"]
            headers = {"Authorization": f"Bearer {session_token}"}
            print("✅ Successfully logged in as super admin")
            
            # Check character limits
            limits_response = requests.get(f"{BASE_URL}/user/character-limits", headers=headers)
            if limits_response.status_code == 200:
                limits = limits_response.json()
                print(f"✅ Character limits response: {json.dumps(limits, indent=2)}")
            else:
                print(f"❌ Failed to get limits: {limits_response.text}")
                
        else:
            print(f"❌ Login failed: {login_response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Basic API testing completed!")

if __name__ == "__main__":
    print("⏳ Waiting for servers to be ready...")
    time.sleep(2)
    test_character_limits() 