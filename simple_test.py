#!/usr/bin/env python3
"""
Simple test to verify OpenRouter integration is working
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_handler import LLMHandler
from main_agent import ConfigLoader

def simple_test():
    """Test basic functionality"""
    
    print("🔍 Simple OpenRouter Test")
    print("=" * 40)
    
    try:
        # Initialize
        config_loader = ConfigLoader("agent_config.yaml")
        llm_handler = LLMHandler(config_loader)
        
        # Test basic generation with simple prompt
        result = llm_handler.generate_story_and_image_prompt(
            user_story_prompt="Write a one sentence story about a cat.",
            persona_context="You are a simple storyteller.",
            image_prompt_guidelines="Create a simple image description.",
            character_name="Storyteller"
        )
        
        print(f"Story: '{result.story}'")
        print(f"Image prompt: '{result.image_prompt}'")
        print(f"Input tokens: {result.input_tokens}")
        print(f"Output tokens: {result.output_tokens}")
        
        if result.story or result.image_prompt:
            print("✅ Basic functionality working!")
        else:
            print("❌ No content generated")
            
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = simple_test()
    sys.exit(0 if success else 1)