#!/usr/bin/env python3
"""
Advanced AI Features Testing for KarigorAI
Testing image generation, caption generation, and advanced LLM features

AI Engineer Advanced Testing
"""

import os
import sys
import time
import base64
from io import BytesIO
from datetime import datetime

# Set up environment
os.environ["GOOGLE_GEMINI_API_KEY"] = "AIzaSyBZvAdLiiHli97fB8ftQptkXNi0l_AFLFg"

try:
    from main_agent import CharacterBasedAgent
    from PIL import Image
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)

class AdvancedAITester:
    def __init__(self):
        self.agent = None
    
    def run_advanced_tests(self):
        print(f"\\n{'='*70}")
        print("🎨 AI ENGINEER ADVANCED FEATURES TESTING")
        print(f"{'='*70}")
        print(f"Testing: Image Generation, Caption Generation, Advanced LLM Features")
        print(f"{'='*70}")
        
        try:
            # Initialize agent
            self.agent = CharacterBasedAgent()
            print("✅ Agent initialized successfully")
            
            # Test 1: Image Generation
            self._test_image_generation()
            
            # Test 2: Advanced Story Generation Features
            self._test_advanced_story_features()
            
            # Test 3: Caption Generation (if we can generate test image)
            self._test_caption_generation()
            
            # Test 4: Performance Edge Cases
            self._test_performance_edge_cases()
            
            print(f"\\n{'='*70}")
            print("🏆 ADVANCED TESTING COMPLETE")
            print(f"{'='*70}")
            
        except Exception as e:
            print(f"❌ CRITICAL ERROR: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if self.agent:
                self.agent.cleanup()
    
    def _test_image_generation(self):
        """Test image generation with different quality settings."""
        print(f"\\n🖼️  TESTING IMAGE GENERATION")
        print("-" * 50)
        
        if not self.agent.load_character("himu"):
            print("❌ Failed to load character for image generation test")
            return
        
        # Test image prompts
        test_prompts = [
            "একটি সুন্দর বাগানে ফুলের মধ্যে প্রজাপতি",
            "রাতের আকাশে উজ্জ্বল তারা এবং চাঁদ",
            "পুরাতন বইয়ের উপর মোমবাতির আলো"
        ]
        
        quality_settings = ["standard", "high", "ultra"]
        
        for i, prompt in enumerate(test_prompts[:2]):  # Test first 2 to save time
            print(f"\\n🎨 Test {i+1}: {prompt[:40]}...")
            
            for quality in quality_settings[:2]:  # Test standard and high
                print(f"  Testing {quality} quality...")
                
                start_time = time.time()
                try:
                    image_data = self.agent.generate_image(prompt, quality=quality, size="512x512")
                    generation_time = time.time() - start_time
                    
                    if image_data and not image_data.startswith("Error"):
                        print(f"    ✅ Generated in {generation_time:.2f}s | Size: {len(image_data)} chars")
                        
                        # Try to decode and verify it's valid base64 image data
                        try:
                            decoded_data = base64.b64decode(image_data)
                            print(f"    📊 Decoded size: {len(decoded_data)} bytes")
                            
                            # Check if it's a valid image format
                            if decoded_data.startswith(b'<svg') or decoded_data.startswith(b'\\x89PNG') or decoded_data.startswith(b'\\xff\\xd8'):
                                print(f"    🖼️  Valid image format detected")
                            else:
                                print(f"    ⚠️  Generated placeholder format")
                            
                        except Exception as decode_error:
                            print(f"    ⚠️  Base64 decode issue: {str(decode_error)[:50]}")
                    else:
                        print(f"    ❌ Generation failed: {str(image_data)[:100]}")
                        
                except Exception as e:
                    generation_time = time.time() - start_time
                    print(f"    ❌ Error in {generation_time:.2f}s: {str(e)[:100]}")
    
    def _test_advanced_story_features(self):
        """Test advanced story generation features."""
        print(f"\\n📚 TESTING ADVANCED STORY FEATURES")
        print("-" * 50)
        
        if not self.agent.load_character("himu"):
            print("❌ Failed to load character")
            return
        
        # Test 1: Long complex narrative
        print("\\n📖 Testing complex narrative generation...")
        complex_prompt = ("তিনটি ভিন্ন সময়কালে ঘটে যাওয়া ঘটনা - অতীত, বর্তমান এবং ভবিষ্যৎ - "
                        "যেগুলো একটি রহস্যময় সূত্রে জড়িত। প্রতিটি সময়কালে একজন করে চরিত্র আছে "
                        "যাদের জীবন অদৃশ্য সুতোয় বাঁধা।")
        
        start_time = time.time()
        story, image_prompt, model_name, input_tokens, output_tokens = self.agent.generate_story_and_image(complex_prompt)
        complex_time = time.time() - start_time
        
        if not story.startswith("Error"):
            print(f"✅ Complex narrative: {complex_time:.2f}s | {len(story)} chars")
            print(f"   📊 Tokens: {input_tokens}→{output_tokens} | Efficiency: {output_tokens/input_tokens:.2f}")
            
            # Analyze narrative complexity
            complexity_score = self._analyze_narrative_complexity(story)
            print(f"   🧠 Narrative complexity: {complexity_score:.1f}/10")
        else:
            print(f"❌ Complex generation failed: {story[:100]}")
        
        # Test 2: Genre adaptation
        print("\\n🎭 Testing genre adaptation...")
        genres = {
            "mystery": "একটি পুরানো বাড়িতে রহস্যজনক ঘটনা",
            "romance": "দুইজন বিপরীত স্বভাবের মানুষের প্রেমের গল্প", 
            "sci-fi": "ভবিষ্যতের পৃথিবীতে কৃত্রিম বুদ্ধিমত্তার সাথে মানুষের সম্পর্ক"
        }
        
        for genre, prompt in genres.items():
            print(f"  🎬 Testing {genre}...")
            start_time = time.time()
            story, _, _, _, _ = self.agent.generate_story_and_image(prompt)
            genre_time = time.time() - start_time
            
            if not story.startswith("Error"):
                genre_score = self._analyze_genre_consistency(story, genre)
                print(f"    ✅ {genre_time:.2f}s | Genre consistency: {genre_score:.1f}/10")
            else:
                print(f"    ❌ Failed")
    
    def _test_caption_generation(self):
        """Test caption generation from images."""
        print(f"\\n🖼️  TESTING CAPTION GENERATION")
        print("-" * 50)
        
        if not self.agent.load_character("himu"):
            print("❌ Failed to load character")
            return
        
        # Create a simple test image (PNG)
        try:
            # Create a simple test image
            img = Image.new('RGB', (200, 200), color='lightblue')
            img_buffer = BytesIO()
            img.save(img_buffer, format='PNG')
            image_bytes = img_buffer.getvalue()
            
            print("✅ Test image created (200x200 light blue)")
            
            # Test different output formats
            formats_to_test = [
                ("Short Caption", "neutral", 50),
                ("Descriptive Paragraph", "humorous", 100),
                ("Poem", "mysterious", 80)
            ]
            
            for output_format, tone, length in formats_to_test:
                print(f"\\n📝 Testing {output_format} with {tone} tone...")
                
                start_time = time.time()
                try:
                    caption, model_name, input_tokens, output_tokens, gen_time_ms = self.agent.generate_caption_from_image(
                        image_data=image_bytes,
                        output_format=output_format,
                        tone=tone,
                        length=length
                    )
                    total_time = time.time() - start_time
                    
                    if not caption.startswith("Error") and not caption.startswith("⚠️"):
                        print(f"✅ Generated in {total_time:.2f}s")
                        print(f"   📊 Caption length: {len(caption)} chars")
                        print(f"   🤖 Tokens: {input_tokens}→{output_tokens}")
                        print(f"   📝 Preview: {caption[:100]}...")
                        
                        # Analyze caption quality
                        quality_score = self._analyze_caption_quality(caption, output_format)
                        print(f"   🎯 Quality score: {quality_score:.1f}/10")
                    else:
                        print(f"❌ Caption generation result: {caption[:200]}")
                        
                except Exception as e:
                    total_time = time.time() - start_time
                    print(f"❌ Error in {total_time:.2f}s: {str(e)}")
            
        except Exception as e:
            print(f"❌ Image creation failed: {e}")
    
    def _test_performance_edge_cases(self):
        """Test performance under edge conditions."""
        print(f"\\n⚡ TESTING PERFORMANCE EDGE CASES")
        print("-" * 50)
        
        if not self.agent.load_character("test"):
            print("❌ Failed to load character")
            return
        
        # Test 1: Very short prompts
        print("\\n🔍 Testing minimal prompts...")
        minimal_prompts = ["গল্প", "ভালোবাসা", "রাত", "স্বপ্ন"]
        
        for prompt in minimal_prompts[:2]:  # Test first 2
            start_time = time.time()
            story, _, _, _, _ = self.agent.generate_story_and_image(prompt)
            response_time = time.time() - start_time
            
            success = not story.startswith("Error")
            print(f"  '{prompt}': {'✅' if success else '❌'} {response_time:.2f}s | "
                  f"{len(story) if success else 0} chars")
        
        # Test 2: Rapid sequential requests
        print("\\n🔥 Testing rapid sequential generation...")
        rapid_prompts = ["ছোট গল্প", "বৃষ্টি", "সূর্যাস্ত"]
        
        total_rapid_time = 0
        successful_rapid = 0
        
        for i, prompt in enumerate(rapid_prompts):
            print(f"  Rapid test {i+1}/3...")
            start_time = time.time()
            story, _, _, _, _ = self.agent.generate_story_and_image(prompt)
            response_time = time.time() - start_time
            total_rapid_time += response_time
            
            if not story.startswith("Error"):
                successful_rapid += 1
                print(f"    ✅ {response_time:.2f}s")
            else:
                print(f"    ❌ {response_time:.2f}s")
        
        avg_rapid_time = total_rapid_time / len(rapid_prompts)
        print(f"\\n📊 Rapid generation summary:")
        print(f"   Average time: {avg_rapid_time:.2f}s")
        print(f"   Success rate: {successful_rapid}/{len(rapid_prompts)}")
        print(f"   Consistency: {'✅' if successful_rapid == len(rapid_prompts) else '⚠️'}")
    
    def _analyze_narrative_complexity(self, story: str) -> float:
        """Analyze narrative complexity."""
        if not story:
            return 0.0
        
        score = 5.0
        
        # Check for multiple time references
        time_indicators = ["অতীত", "বর্তমান", "ভবিষ্যৎ", "আগে", "এখন", "পরে", "তখন"]
        score += sum(0.5 for indicator in time_indicators if indicator in story)
        
        # Check for character complexity
        if len(story.split()) > 200:
            score += 2
        
        # Check for narrative depth
        depth_indicators = ["কারণ", "ফলে", "যদিও", "কিন্তু", "অবশেষে"]
        score += sum(0.3 for indicator in depth_indicators if indicator in story)
        
        return min(10.0, score)
    
    def _analyze_genre_consistency(self, story: str, genre: str) -> float:
        """Analyze genre consistency."""
        if not story:
            return 0.0
        
        score = 5.0
        
        if genre == "mystery":
            mystery_words = ["রহস্য", "অজানা", "গোপন", "লুকানো", "বিস্ময়"]
            score += sum(0.8 for word in mystery_words if word in story)
            
        elif genre == "romance":
            romance_words = ["ভালোবাসা", "প্রেম", "হৃদয়", "মন", "অনুভূতি"]
            score += sum(0.8 for word in romance_words if word in story)
            
        elif genre == "sci-fi":
            scifi_words = ["প্রযুক্তি", "ভবিষ্যৎ", "কৃত্রিম", "বিজ্ঞান", "যন্ত্র"]
            score += sum(0.8 for word in scifi_words if word in story)
        
        return min(10.0, score)
    
    def _analyze_caption_quality(self, caption: str, output_format: str) -> float:
        """Analyze caption quality."""
        if not caption:
            return 0.0
        
        score = 5.0
        
        # Check length appropriateness
        if output_format == "Short Caption" and 20 <= len(caption) <= 100:
            score += 2
        elif output_format == "Descriptive Paragraph" and 100 <= len(caption) <= 300:
            score += 2
        elif output_format == "Poem" and 50 <= len(caption) <= 200:
            score += 2
        
        # Check for descriptive language
        descriptive_words = ["সুন্দর", "উজ্জ্বল", "রঙিন", "শান্ত", "সুন্দর"]
        score += sum(0.5 for word in descriptive_words if word in caption)
        
        # Check proper structure
        if "।" in caption:
            score += 1
        
        return min(10.0, score)

def main():
    """Run advanced AI features test."""
    tester = AdvancedAITester()
    tester.run_advanced_tests()

if __name__ == "__main__":
    main()