#!/usr/bin/env python3
"""Debug script to test Google API key issues."""

import os
import sys
from dotenv import load_dotenv
from pathlib import Path
import google.generativeai as genai

def test_api_key():
    """Test the API key in various ways."""
    
    print("=" * 60)
    print("API KEY DEBUG TEST")
    print("=" * 60)
    
    # Method 1: Direct from environment
    print("\n1. Testing direct environment variable:")
    api_key_env = os.getenv("GOOGLE_API_KEY")
    print(f"   From os.getenv(): {api_key_env[:20] if api_key_env else 'None'}...")
    
    # Method 2: Load .env file explicitly
    print("\n2. Testing with explicit .env load:")
    env_path = Path(__file__).parent / '.env'
    print(f"   .env path: {env_path}")
    print(f"   .env exists: {env_path.exists()}")
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            lines = f.readlines()
            for line in lines:
                if line.startswith("GOOGLE_API_KEY"):
                    print(f"   Found in .env: {line.strip()[:40]}...")
                    break
    
    # Method 3: Load with dotenv
    print("\n3. Testing with dotenv:")
    load_dotenv(dotenv_path=env_path, override=True)
    api_key_dotenv = os.getenv("GOOGLE_API_KEY")
    print(f"   After dotenv: {api_key_dotenv[:20] if api_key_dotenv else 'None'}...")
    
    # Method 4: Hardcoded test
    print("\n4. Testing hardcoded key:")
    api_key_hardcoded = "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
    print(f"   Hardcoded: {api_key_hardcoded[:20]}...")
    
    # Test with Gemini API
    print("\n5. Testing with Google Gemini API:")
    
    test_keys = [
        ("Environment", api_key_env),
        ("Dotenv", api_key_dotenv),
        ("Hardcoded", api_key_hardcoded)
    ]
    
    for name, key in test_keys:
        if not key:
            print(f"   [{name}] No key available")
            continue
            
        print(f"\n   Testing {name} key: {key[:20]}...")
        try:
            genai.configure(api_key=key)
            model = genai.GenerativeModel('gemini-2.5-pro')
            
            # Simple test
            response = model.generate_content("Say 'test successful' in exactly 2 words")
            print(f"   [{name}] ✅ SUCCESS - Response: {response.text[:50] if response.text else 'No text'}...")
            
        except Exception as e:
            error_msg = str(e)
            if "API_KEY_INVALID" in error_msg:
                print(f"   [{name}] ❌ INVALID KEY")
            elif "quota" in error_msg.lower():
                print(f"   [{name}] ⚠️ QUOTA EXCEEDED (key is valid)")
            else:
                print(f"   [{name}] ❌ ERROR: {error_msg[:100]}...")
    
    print("\n" + "=" * 60)
    print("RECOMMENDATIONS:")
    print("=" * 60)
    
    if api_key_dotenv and api_key_dotenv == api_key_hardcoded:
        print("✅ Environment is correctly loading the API key")
    else:
        print("❌ Environment is NOT loading the API key correctly")
        
    print("\nTo fix:")
    print("1. Ensure .env file has: GOOGLE_API_KEY=AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc")
    print("2. Restart the API server after fixing .env")
    print("3. Check if the key has billing enabled at: https://console.cloud.google.com")

if __name__ == "__main__":
    test_api_key()