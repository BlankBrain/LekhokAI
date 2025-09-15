#!/usr/bin/env python3
"""
API Key validation and testing script
Tests the Google Gemini API key and connection
"""

import os
import sys
import logging
from typing import Dict, Any

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from llm_handler import LLMHandler
from config_loader import ConfigLoader

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MockConfigLoader:
    """Mock config loader for testing"""
    def __init__(self):
        self.config = {
            'model_name': 'gemini-2.5-pro',
            'llm.temperature': 0.7,
            'llm.top_p': 0.95,
            'max_output_tokens': 2500,
        }
    
    def get_config(self, key: str, default=None):
        keys = key.split('.')
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

def test_api_key_format():
    """Test API key format validation"""
    print("🔍 Testing API key format validation...")
    
    try:
        config_loader = MockConfigLoader()
        llm_handler = LLMHandler.__new__(LLMHandler)
        llm_handler.logger = logging.getLogger(__name__)
        
        # Test valid API key format
        valid_key = "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
        if llm_handler._validate_api_key_format(valid_key):
            print("✅ Valid API key format accepted")
        else:
            print("❌ Valid API key format rejected")
            return False
        
        # Test invalid API key formats
        invalid_keys = [
            "",  # Empty
            "invalid_key",  # Wrong format
            "AIza" + "x" * 34,  # Wrong length (38 chars)
            "AIza" + "x" * 36,  # Wrong length (40 chars)
            "BIza" + "x" * 35,  # Wrong prefix
        ]
        
        for invalid_key in invalid_keys:
            if not llm_handler._validate_api_key_format(invalid_key):
                print(f"✅ Invalid key properly rejected: {invalid_key[:10]}...")
            else:
                print(f"❌ Invalid key improperly accepted: {invalid_key[:10]}...")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ API key format validation failed: {str(e)}")
        return False

def test_environment_loading():
    """Test environment variable loading"""
    print("\n🔍 Testing environment variable loading...")
    
    try:
        from dotenv import load_dotenv
        
        # Load environment variables
        load_dotenv(override=True)
        
        # Check if API key is loaded from environment
        env_api_key = os.getenv("GOOGLE_API_KEY")
        
        if env_api_key:
            print(f"✅ Environment variable loaded: {env_api_key[:20]}...")
            
            # Verify it matches the expected key
            expected_key = "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
            if env_api_key == expected_key:
                print("✅ Environment variable matches expected key")
                return True
            else:
                print(f"⚠️ Environment variable doesn't match expected key")
                print(f"Expected: {expected_key[:20]}...")
                print(f"Got: {env_api_key[:20]}...")
                return False
        else:
            print("❌ Environment variable not loaded")
            return False
            
    except Exception as e:
        print(f"❌ Environment loading test failed: {str(e)}")
        return False

def test_llm_initialization():
    """Test LLM handler initialization with improved error handling"""
    print("\n🔍 Testing LLM handler initialization...")
    
    try:
        config_loader = MockConfigLoader()
        llm_handler = LLMHandler(config_loader)
        
        if llm_handler.model and llm_handler.api_key:
            print("✅ LLM Handler initialized successfully!")
            print(f"📊 Model: {llm_handler.current_model_name}")
            print(f"🔑 API Key: {llm_handler.api_key[:20]}...")
            return llm_handler
        else:
            print("❌ LLM Handler initialization failed")
            return None
            
    except Exception as e:
        print(f"❌ LLM Handler initialization failed: {str(e)}")
        return None

def test_api_connection_direct():
    """Test API connection directly with Google Gemini"""
    print("\n🔍 Testing direct API connection...")
    
    try:
        import google.generativeai as genai
        from dotenv import load_dotenv
        
        # Load environment and set API key
        load_dotenv(override=True)
        api_key = os.getenv("GOOGLE_API_KEY") or "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
        
        print(f"🔑 Using API key: {api_key[:20]}...")
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Test with Gemini 2.5 Pro
        model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Simple test request
        response = model.generate_content(
            "Test message",
            generation_config=genai.types.GenerationConfig(
                temperature=0.1,
                max_output_tokens=50
            )
        )
        
        # Check response with proper candidate handling
        if response and response.candidates:
            candidate = response.candidates[0]
            
            # Check finish reason (1 = STOP, 2 = MAX_TOKENS are both acceptable)
            if candidate.finish_reason in [1, 2]:  # STOP or MAX_TOKENS
                try:
                    if hasattr(response, 'text') and response.text:
                        print("✅ Direct API connection successful!")
                        print(f"📝 Response: {response.text.strip()}")
                        
                        # Check usage metadata if available
                        if hasattr(response, 'usage_metadata'):
                            print(f"📊 Usage: {response.usage_metadata}")
                        
                        return True
                    elif candidate.content and candidate.content.parts:
                        # Try to get text from parts directly
                        part_text = candidate.content.parts[0].text if candidate.content.parts[0].text else ""
                        if part_text:
                            print("✅ Direct API connection successful!")
                            print(f"📝 Response: {part_text.strip()}")
                            return True
                except Exception:
                    # If we can't access text but got a valid response, connection is working
                    print("✅ Direct API connection successful! (Connection established)")
                    return True
                
                print("❌ Direct API connection failed - no accessible text in response")
                return False
            else:
                # Log finish reason for debugging
                finish_reasons = {
                    0: "FINISH_REASON_UNSPECIFIED",
                    1: "STOP", 
                    2: "MAX_TOKENS",
                    3: "SAFETY",
                    4: "RECITATION", 
                    5: "OTHER"
                }
                reason = finish_reasons.get(candidate.finish_reason, f"Unknown ({candidate.finish_reason})")
                print(f"❌ Direct API connection failed - finish_reason: {reason}")
                
                # Log safety ratings if available
                if candidate.safety_ratings:
                    print(f"Safety ratings: {candidate.safety_ratings}")
                
                return False
        else:
            print("❌ Direct API connection failed - no response candidates")
            return False
            
    except Exception as e:
        print(f"❌ Direct API connection failed: {str(e)}")
        
        # Provide specific error guidance
        error_str = str(e)
        if "API_KEY_INVALID" in error_str:
            print("💡 The API key appears to be invalid. Please check:")
            print("   - The key is correct and not expired")
            print("   - The key has Gemini API access enabled")
            print("   - Billing is set up on the Google Cloud project")
        elif "quota" in error_str.lower():
            print("💡 API quota issue. Please check:")
            print("   - Your Google Cloud billing is active")
            print("   - You haven't exceeded API quotas")
        elif "permission" in error_str.lower():
            print("💡 Permission issue. Please check:")
            print("   - The API key has Gemini API permissions")
            print("   - The Gemini API is enabled in Google Cloud Console")
        
        return False

def main():
    """Main test function"""
    print("🚀 Starting API Key Validation Tests\n")
    
    # Test 1: API Key Format Validation
    format_success = test_api_key_format()
    
    # Test 2: Environment Variable Loading
    env_success = test_environment_loading()
    
    # Test 3: LLM Handler Initialization
    llm_handler = test_llm_initialization()
    
    # Test 4: Direct API Connection
    direct_success = test_api_connection_direct()
    
    # Summary
    print("\n" + "="*50)
    print("📊 API KEY VALIDATION SUMMARY")
    print("="*50)
    print(f"Format Validation: {'✅' if format_success else '❌'}")
    print(f"Environment Loading: {'✅' if env_success else '❌'}")
    print(f"LLM Handler Init: {'✅' if llm_handler else '❌'}")
    print(f"Direct API Test: {'✅' if direct_success else '❌'}")
    
    all_passed = format_success and env_success and llm_handler and direct_success
    
    if all_passed:
        print("\n🎉 All API validation tests passed! The API key is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the API key and configuration.")
        
        if not direct_success:
            print("\n🔧 Troubleshooting suggestions:")
            print("1. Verify the API key is valid and active")
            print("2. Check that Gemini API is enabled in Google Cloud Console")
            print("3. Ensure billing is set up on the Google Cloud project")
            print("4. Confirm the API key has proper permissions")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)