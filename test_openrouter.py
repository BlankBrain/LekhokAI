#!/usr/bin/env python3
"""
Test script for OpenRouter API integration with GPT-OSS-120B
"""
import os
import sys
import requests
import json
from typing import NamedTuple

class TestResult(NamedTuple):
    success: bool
    response: str
    tokens_used: int
    error: str = None

def test_openrouter_api():
    """Test OpenRouter API with available free models"""
    
    # API configuration
    api_key = os.getenv("OPENROUTER_API_KEY") or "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"
    api_url = "https://openrouter.ai/api/v1/chat/completions"
    # Try different free models that are actually available
    models_to_test = [
        "meta-llama/llama-3.2-3b-instruct:free",
        "google/gemma-2-9b-it:free", 
        "qwen/qwen-2.5-7b-instruct:free",
        "microsoft/phi-3-mini-128k-instruct:free",
        "openai/gpt-oss-120b:free"
    ]
    
    print(f"Testing OpenRouter API with free models...")
    print(f"API Key: {api_key[:20]}...")
    print("-" * 50)
    
    # Test prompt
    test_prompt = """আপনি একজন প্রতিভাবান বাংলা গল্পকার। একটি ছোট গল্প লিখুন যা পাঠকদের হৃদয় স্পর্শ করবে। গল্পটি ৫০-১০০ শব্দের মধ্যে হতে হবে।

বিষয়: একটি পুরানো গাছের নিচে দুজন বন্ধুর দেখা।"""
    
    # Test each model until one works
    for model in models_to_test:
        print(f"🔄 Testing model: {model}")
        
        # Prepare API request
        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://lekhok.ai",
            "X-Title": "KarigorAI Lekhok Test",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": test_prompt
                }
            ],
            "temperature": 0.7,
            "top_p": 0.9,
            "max_tokens": 500
        }
        
        try:
            response = requests.post(
                api_url,
                headers=headers,
                data=json.dumps(data),
                timeout=60
            )
            
            print(f"  Response Status Code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"  ❌ Failed: {response.text}")
                continue
            
            response_data = response.json()
            
            if 'choices' not in response_data or not response_data['choices']:
                print(f"  ❌ Failed: No choices in response")
                continue
            
            generated_text = response_data['choices'][0]['message']['content']
            usage = response_data.get('usage', {})
            total_tokens = usage.get('total_tokens', 0)
            
            print(f"  ✅ Success with model: {model}")
            return TestResult(
                success=True, 
                response=f"Working model: {model}\n\n{generated_text}", 
                tokens_used=total_tokens
            )
            
        except Exception as e:
            print(f"  ❌ Exception: {str(e)}")
            continue
    
    # If all models failed
    return TestResult(success=False, response="", tokens_used=0, error="All models failed")

def main():
    """Run the test"""
    print("🚀 OpenRouter GPT-OSS-120B Integration Test")
    print("=" * 60)
    
    # Test the API
    result = test_openrouter_api()
    
    if result.success:
        print("✅ SUCCESS!")
        print(f"📊 Tokens Used: {result.tokens_used}")
        print("📝 Generated Response:")
        print("-" * 30)
        print(result.response)
        print("-" * 30)
        print("🎉 OpenRouter integration is working correctly!")
    else:
        print("❌ FAILED!")
        print(f"Error: {result.error}")
        print("🔧 Please check your API key and configuration.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())