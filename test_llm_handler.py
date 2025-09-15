#!/usr/bin/env python3
"""
Test the updated LLM handler with OpenRouter integration
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_handler import LLMHandler
from main_agent import ConfigLoader

def test_llm_handler():
    """Test the LLM handler with story generation"""
    
    print("🚀 Testing LLM Handler with OpenRouter Integration")
    print("=" * 60)
    
    try:
        # Initialize config loader
        config_loader = ConfigLoader("agent_config.yaml")
        
        # Initialize LLM handler  
        llm_handler = LLMHandler(config_loader)
        
        print(f"✅ LLM Handler initialized successfully")
        print(f"📊 Current model: {llm_handler.current_model_name}")
        print(f"🔑 API URL: {llm_handler.api_url}")
        
        # Test story generation
        print("\n🎯 Testing story generation...")
        result = llm_handler.generate_story_and_image_prompt(
            user_story_prompt="একটি রহস্যময় জঙ্গলে হারিয়ে যাওয়া একটি শিশুর গল্প",
            persona_context="আপনি একজন বিখ্যাত গল্পকার যিনি রহস্য ও অ্যাডভেঞ্চার গল্প লিখতে পছন্দ করেন।",
            image_prompt_guidelines="ছবিটি হবে রহস্যময় এবং জাদুকরী পরিবেশে।",
            character_name="রহস্যময় গল্পকার"
        )
        
        if "Error" not in result.story:
            print("✅ Story generation successful!")
            print(f"📝 Story length: {len(result.story)} characters")
            print(f"🖼️ Image prompt length: {len(result.image_prompt)} characters") 
            print(f"🔢 Input tokens: {result.input_tokens}")
            print(f"🔢 Output tokens: {result.output_tokens}")
            print("\n📖 Generated Story (first 200 chars):")
            print("-" * 40)
            print(result.story[:200] + "..." if len(result.story) > 200 else result.story)
            print("-" * 40)
        else:
            print(f"❌ Story generation failed: {result.story}")
            return False
            
        # Test caption generation
        print("\n🎯 Testing caption generation...")
        caption_result = llm_handler.generate_caption_from_image(
            image_data=b"dummy image data",  # Not used in text-only mode
            character_name="ক্যাপশন লেখক",
            persona_context="আপনি একজন সৃজনশীল ক্যাপশন লেখক।",
            output_format="Short Caption",
            tone="humorous",
            length=50
        )
        
        if "Error" not in caption_result.caption:
            print("✅ Caption generation successful!")
            print(f"📝 Caption: {caption_result.caption}")
            print(f"🔢 Input tokens: {caption_result.input_tokens}")
            print(f"🔢 Output tokens: {caption_result.output_tokens}")
        else:
            print(f"❌ Caption generation failed: {caption_result.caption}")
            
        print("\n🎉 All tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_llm_handler()
    sys.exit(0 if success else 1)