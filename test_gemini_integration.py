#!/usr/bin/env python3
"""
Test script for Gemini 2.5 Pro integration
Tests the LLM handler with the new Google Gemini API setup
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
            'caption_generation': {
                'default_settings': {
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'max_output_tokens': 1000
                }
            }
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

def test_api_connection():
    """Test basic API connection"""
    print("🔍 Testing Google Gemini API connection...")
    
    try:
        import google.generativeai as genai
        
        # Set up API key
        api_key = os.getenv("GOOGLE_API_KEY") or "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
        genai.configure(api_key=api_key)
        
        # Test basic connection
        model = genai.GenerativeModel('gemini-2.5-pro')
        response = model.generate_content("Hello, how are you?")
        
        if response and response.text:
            print("✅ API connection successful!")
            print(f"📝 Test response: {response.text[:100]}...")
            return True
        else:
            print("❌ API connection failed - no response")
            return False
            
    except Exception as e:
        print(f"❌ API connection failed: {str(e)}")
        return False

def test_llm_handler_initialization():
    """Test LLM handler initialization"""
    print("\n🔍 Testing LLM Handler initialization...")
    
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

def test_story_generation(llm_handler):
    """Test story generation functionality"""
    print("\n🔍 Testing story generation...")
    
    try:
        # Test with simple Bengali story prompt
        user_prompt = "একটি রহস্যময় বাগানের গল্প"
        persona_context = """
        চরিত্র: একজন রহস্যময় এবং দার্শনিক লেখক
        বৈশিষ্ট্য: গভীর চিন্তাশীল, রহস্যপ্রিয়, প্রকৃতিপ্রেমী
        লেখার ধরন: কাব্যিক, রহস্যময়, দর্শনমূলক
        """
        image_guidelines = "একটি সুন্দর এবং রহস্যময় দৃশ্যের বর্ণনা"
        
        result = llm_handler.generate_story_and_image_prompt(
            user_story_prompt=user_prompt,
            persona_context=persona_context,
            image_prompt_guidelines=image_guidelines,
            character_name="Test Character"
        )
        
        if result.story and "Error" not in result.story:
            print("✅ Story generation successful!")
            print(f"📝 Story (first 200 chars): {result.story[:200]}...")
            print(f"🖼️ Image prompt: {result.image_prompt[:100]}...")
            print(f"📊 Model used: {result.model_name}")
            print(f"🔢 Tokens - Input: {result.input_tokens}, Output: {result.output_tokens}")
            return True
        else:
            print(f"❌ Story generation failed: {result.story}")
            return False
            
    except Exception as e:
        print(f"❌ Story generation failed: {str(e)}")
        return False

def test_simple_text_generation(llm_handler):
    """Test simple text generation to verify model is working"""
    print("\n🔍 Testing simple text generation...")
    
    try:
        # Use the model directly for a simple test
        if hasattr(llm_handler.model, 'generate_content'):
            response = llm_handler.model.generate_content("বাংলায় একটি ছোট কবিতা লিখুন।")
            
            if response and response.text:
                print("✅ Simple text generation successful!")
                print(f"📝 Response: {response.text[:200]}...")
                return True
            else:
                print("❌ Simple text generation failed - no response")
                return False
        else:
            print("❌ Model does not have generate_content method")
            return False
            
    except Exception as e:
        print(f"❌ Simple text generation failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Gemini 2.5 Pro Integration Tests\n")
    
    # Test 1: API Connection
    api_success = test_api_connection()
    
    # Test 2: LLM Handler Initialization
    llm_handler = test_llm_handler_initialization()
    
    if not llm_handler:
        print("\n❌ Cannot proceed with further tests - LLM Handler failed to initialize")
        return
    
    # Test 3: Simple text generation
    simple_success = test_simple_text_generation(llm_handler)
    
    # Test 4: Story generation
    story_success = test_story_generation(llm_handler)
    
    # Summary
    print("\n" + "="*50)
    print("📊 TEST SUMMARY")
    print("="*50)
    print(f"API Connection: {'✅' if api_success else '❌'}")
    print(f"LLM Handler Init: {'✅' if llm_handler else '❌'}")
    print(f"Simple Generation: {'✅' if simple_success else '❌'}")
    print(f"Story Generation: {'✅' if story_success else '❌'}")
    
    all_passed = api_success and llm_handler and simple_success and story_success
    
    if all_passed:
        print("\n🎉 All tests passed! Gemini 2.5 Pro integration is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)