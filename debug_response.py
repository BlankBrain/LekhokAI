#!/usr/bin/env python3
"""
Debug the actual response from OpenRouter to understand the format
"""
import requests
import json
import os

def debug_openrouter_response():
    """Debug OpenRouter API response format"""
    
    api_key = os.getenv("OPENROUTER_API_KEY") or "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"
    api_url = "https://openrouter.ai/api/v1/chat/completions"
    model = "google/gemma-2-9b-it:free"
    
    # Simple test prompt to see response format
    test_prompt = """Write a short Bengali story about two friends meeting under an old tree. Include an image description at the end starting with "Image Prompt:" """
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://lekhok.ai", 
        "X-Title": "KarigorAI Lekhok Debug",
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
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(
            api_url,
            headers=headers,
            data=json.dumps(data),
            timeout=60
        )
        
        print("🔍 DEBUG: OpenRouter API Response Analysis")
        print("=" * 60)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"Full Response Keys: {list(response_data.keys())}")
            
            if 'choices' in response_data:
                print(f"Choices Count: {len(response_data['choices'])}")
                choice = response_data['choices'][0]
                print(f"Choice Keys: {list(choice.keys())}")
                
                if 'message' in choice:
                    message = choice['message']
                    print(f"Message Keys: {list(message.keys())}")
                    content = message.get('content', '')
                    
                    print(f"\nContent Length: {len(content)}")
                    print("Content Preview (first 300 chars):")
                    print("-" * 50)
                    print(content[:300] + ("..." if len(content) > 300 else ""))
                    print("-" * 50)
                    
                    print(f"\nFull Content:")
                    print("=" * 50)
                    print(content)
                    print("=" * 50)
            
            if 'usage' in response_data:
                usage = response_data['usage']
                print(f"\nToken Usage: {usage}")
                
        else:
            print(f"Error Response: {response.text}")
            
    except Exception as e:
        print(f"Exception: {str(e)}")

if __name__ == "__main__":
    debug_openrouter_response()