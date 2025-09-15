from typing import Dict, Any, Optional, Tuple, NamedTuple
import logging
import os
import base64
import requests
import time
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables immediately when module is imported
# This ensures the API key is available before any class initialization
load_dotenv(override=True)

class GenerationResult(NamedTuple):
    """Result of story and image prompt generation."""
    story: str
    image_prompt: str
    model_name: str
    input_tokens: int
    output_tokens: int

class ImageGenerationResult(NamedTuple):
    """Result of image generation."""
    image_data: str
    model_name: str
    prompt_used: str
    generation_time_ms: float

class CaptionGenerationResult(NamedTuple):
    """Result of caption generation from image."""
    caption: str
    model_name: str
    input_tokens: int
    output_tokens: int
    generation_time_ms: float

class LLMHandler:
    def __init__(self, config_loader):
        """Initialize the LLM handler.
        
        Args:
            config_loader: Instance of ConfigLoader for accessing configuration
        """
        self.config_loader = config_loader
        self.logger = logging.getLogger(__name__)
        self.model = None
        self.api_key = None
        self.current_model_name = None
        self._initialize_model()
        
    def _initialize_model(self) -> bool:
        """Initialize the Google Gemini API connection.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Load environment variables with explicit path check and fallback
            from pathlib import Path
            env_path = Path(__file__).parent / '.env'
            if env_path.exists():
                load_dotenv(dotenv_path=env_path, override=True)
            
            # Try to get API key from environment with hardcoded fallback
            self.api_key = (
                os.getenv("GOOGLE_API_KEY") or 
                os.environ.get("GOOGLE_API_KEY") or
                "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
            )
            
            # Validate API key format
            if not self._validate_api_key_format(self.api_key):
                self.logger.error("Invalid Google API key format")
                return False
                
            self.logger.info(f"Loaded Google API key: {self.api_key[:20]}...")
            
            # Configure Google Gemini API
            genai.configure(api_key=self.api_key)
            
            # Get model configuration
            self.current_model_name = self.config_loader.get_config('model_name', 'gemini-2.5-pro')
            
            # Initialize the Gemini model
            self.model = genai.GenerativeModel(self.current_model_name)
            
            # Test the API connection with a simple request
            if self._test_api_connection():
                self.logger.info("Google Gemini API connection successful")
                return True
            else:
                self.logger.error("Google Gemini API test failed")
                return False
            
        except Exception as e:
            self.logger.error(f"Error initializing Google Gemini API: {e}")
            return False
    
    def _validate_api_key_format(self, api_key: str) -> bool:
        """Validate the format of the Google API key.
        
        Args:
            api_key (str): The API key to validate
            
        Returns:
            bool: True if the format is valid, False otherwise
        """
        if not api_key:
            return False
        
        # Google API keys typically start with "AIza" and are 39 characters long
        if not api_key.startswith("AIza"):
            self.logger.error("Google API key should start with 'AIza'")
            return False
            
        if len(api_key) != 39:
            self.logger.error(f"Google API key should be 39 characters long, got {len(api_key)}")
            return False
            
        return True
    
    def _test_api_connection(self) -> bool:
        """Test the API connection with a simple request.
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            # Use a very simple test to verify API access
            test_response = self.model.generate_content(
                "Test message",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=50
                )
            )
            
            # Check if response has candidates and valid content
            if test_response and test_response.candidates:
                candidate = test_response.candidates[0]
                
                # Check finish reason (1 = STOP, 2 = MAX_TOKENS are both acceptable for testing)
                if candidate.finish_reason in [1, 2]:  # STOP or MAX_TOKENS
                    try:
                        # Try to access text, but handle the case where it might not be available
                        if hasattr(test_response, 'text') and test_response.text:
                            self.logger.info(f"API test successful: {test_response.text.strip()[:50]}...")
                            return True
                        elif candidate.content and candidate.content.parts:
                            # Try to get text from the parts directly
                            part_text = candidate.content.parts[0].text if candidate.content.parts[0].text else ""
                            if part_text:
                                self.logger.info(f"API test successful: {part_text.strip()[:50]}...")
                                return True
                    except Exception as text_error:
                        # If we can't get text but the API responded, that's still a successful connection
                        self.logger.info("API test successful: Connection established (text access limited)")
                        return True
                    
                    self.logger.error("API test failed: Response has no accessible text content")
                    return False
                else:
                    # Log the specific finish reason for debugging
                    finish_reasons = {
                        0: "FINISH_REASON_UNSPECIFIED",
                        1: "STOP",
                        2: "MAX_TOKENS",
                        3: "SAFETY",
                        4: "RECITATION",
                        5: "OTHER"
                    }
                    reason = finish_reasons.get(candidate.finish_reason, f"Unknown ({candidate.finish_reason})")
                    self.logger.error(f"API test failed: finish_reason={reason}")
                    
                    # Log safety ratings if available
                    if candidate.safety_ratings:
                        self.logger.error(f"Safety ratings: {candidate.safety_ratings}")
                    
                    return False
            else:
                self.logger.error("API test failed: No valid response candidates")
                return False
                
        except Exception as e:
            self.logger.error(f"API test failed with error: {str(e)}")
            # Log more detailed error information for debugging
            if "API_KEY_INVALID" in str(e):
                self.logger.error("The provided Google API key is invalid or expired")
            elif "quota" in str(e).lower():
                self.logger.error("API quota exceeded or billing not set up")
            elif "permission" in str(e).lower():
                self.logger.error("API key doesn't have permission for Gemini API")
            return False
            
    def generate_story_and_image_prompt(
        self,
        user_story_prompt: str,
        persona_context: str,
        image_prompt_guidelines: str,
        character_name: str
    ) -> GenerationResult:
        """Generate a story and image prompt using Google Gemini 2.5 Pro.
        
        Args:
            user_story_prompt (str): User's story idea
            persona_context (str): Relevant persona context
            image_prompt_guidelines (str): Guidelines for image prompt generation
            character_name (str): Name of the character being used
            
        Returns:
            GenerationResult: Named tuple with story, image_prompt, model_name, and token counts
        """
        # COMPREHENSIVE DEBUG LOGGING for API key issues
        self.logger.info("=" * 50)
        self.logger.info("🔍 STORY GENERATION DEBUG - STARTING")
        self.logger.info("=" * 50)
        
        # Check environment variables in the current process
        import os
        from dotenv import load_dotenv
        current_api_key = os.getenv("GOOGLE_API_KEY")
        self.logger.info(f"🔍 Environment API key: {current_api_key[:20] if current_api_key else 'None'}...")
        
        # Reload environment to be sure
        load_dotenv(override=True)
        reloaded_api_key = os.getenv("GOOGLE_API_KEY")
        self.logger.info(f"🔍 Reloaded API key: {reloaded_api_key[:20] if reloaded_api_key else 'None'}...")
        
        # Check instance variables
        self.logger.info(f"🔍 Instance API key: {self.api_key[:20] if self.api_key else 'None'}...")
        self.logger.info(f"🔍 Model initialized: {bool(self.model)}")
        self.logger.info(f"🔍 Current model name: {self.current_model_name}")
        
        # Always ensure API key is available (failsafe)
        if not self.api_key:
            self.logger.warning("🔄 API key missing, attempting to reinitialize...")
            self._initialize_model()
            
        # Final failsafe - use hardcoded key if still missing
        if not self.api_key:
            self.api_key = "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
            self.logger.warning("🔄 Using hardcoded API key as final fallback")
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.current_model_name or 'gemini-2.5-pro')
        
        # Final check
        if not self.api_key:
            error_msg = "Error: Google API key not found. Please check your .env file."
            self.logger.error(f"❌ {error_msg}")
            return GenerationResult(
                story=error_msg, 
                image_prompt=error_msg,
                model_name=self.current_model_name or "unknown",
                input_tokens=0,
                output_tokens=0
            )
        
        if not self.model:
            error_msg = "Error: Model not initialized"
            self.logger.error(f"❌ {error_msg}")
            return GenerationResult(
                story=error_msg, 
                image_prompt=error_msg,
                model_name=self.current_model_name or "unknown",
                input_tokens=0,
                output_tokens=0
            )
            
        try:
            prompt = f"""**আপনার ভূমিকা (Your Role):**
আপনি "{character_name}" এর পারসোনা ধারণকারী একজন অত্যন্ত প্রতিভাবান এবং সৃজনশীল গল্পকার। আপনার লেখার প্রতিটি শব্দে যেন {character_name} এর নির্লিপ্ততা, পর্যবেক্ষণ ক্ষমতা, কৌতুকবোধ এবং দার্শনিক দৃষ্টিভঙ্গি ফুটে ওঠে।

**কঠোর নির্দেশাবলী (Strict Instructions):**

1.  **গল্পের মূল কেন্দ্রবিন্দু (Core Focus of the Story):** আপনার গল্পের প্রধান উপজীব্য হবে ব্যবহারকারীর দেওয়া "গল্পের মূল ধারণা" (User's Story Idea)। এই ধারণাকে কেন্দ্র করেই সম্পূর্ণ নতুন একটি গল্প তৈরি করুন।
2.  **{character_name} এর চরিত্রায়ণ ({character_name}'s Characterization):** প্রদত্ত "প্রাসঙ্গিক তথ্য ({character_name} এর পারসোনা)" অংশ থেকে {character_name} এর চারিত্রিক বৈশিষ্ট্য, মানসিক গঠন, জীবনদর্শন, আচরণ এবং বাচনভঙ্গি গভীরভাবে আত্মস্থ করুন। গল্পে {character_name} এর প্রতিটি কথা, কাজ এবং চিন্তা যেন তার পারসোনার সাথে সম্পূর্ণ সঙ্গতিপূর্ণ হয়।
3.  **সংলাপ ও বর্ণনা (Dialogue and Narrative):** গল্পটি {character_name} এর নিজস্ব জবানিতে (first-person narrative) অথবা এমনভাবে লিখুন যেন পাঠক {character_name} এর চিন্তার জগতের অংশ হয়ে যায়।
4.  **কপি করবেন না (Strictly No Copying):** "প্রাসঙ্গিক তথ্য ({character_name} এর পারসোনা)" বা "ইমেজ প্রম্পট তৈরির নির্দেশিকা" থেকে কোনো বাক্য, অনুচ্ছেদ বা গল্পের অংশ সরাসরি আপনার নতুন গল্প বা ইমেজ প্রম্পটে **কপি করা যাবে না**। এগুলো শুধুমাত্র ধারণা ও ভঙ্গি বোঝার জন্য। আপনাকে একটি **সম্পূর্ণ মৌলিক ও নতুন** গল্প এবং তার জন্য একটি **সম্পূর্ণ মৌলিক ও নতুন** ইমেজ প্রম্পট তৈরি করতে হবে।
5.  **সমন্বয় (Integration):** ব্যবহারকারীর দেওয়া "গল্পের মূল ধারণা"র সাথে {character_name} এর পারসোনা ও তার জগৎকে সৃজনশীলভাবে সমন্বয় ঘটান।
6.  **ভাষা (Language):** গল্পটি অবশ্যই প্রাঞ্জল, সাহিত্যিক মানসম্পন্ন বাংলায় লিখতে হবে।
7.  **অপ্রাসঙ্গিকতা পরিহার (Avoid Irrelevance):** যদি গল্প তৈরির মতো যথেষ্ট উপাদান না থাকে, তবে একটি সংক্ষিপ্ত, {character_name} সুলভ রহস্যময় মন্তব্য করুন।

---
**প্রাসঙ্গিক তথ্য ({character_name} এর পারসোনা, লেখার সাধারণ ধরণ, টাইমলাইন ইত্যাদি):**
{persona_context}
---

**ইমেজ প্রম্পট তৈরির নির্দেশিকা (Guidelines for Image Prompt Generation):**
{image_prompt_guidelines}
---

**গল্পের মূল ধারণা (User's Story Idea - এই অংশটির উপর বিশেষভাবে নজর দিন এবং এটিকে কেন্দ্র করে সম্পূর্ণ নতুন একটি "{character_name}" গল্প তৈরি করুন):**
{user_story_prompt}
---

**আপনার কাজ (Your Task):**

**প্রথম ধাপ:** উপরের কঠোর নির্দেশাবলী এবং {character_name} এর পারসোনা অনুসরণ করে, "গল্পের মূল ধারণা" টিকে কেন্দ্র করে একটি সম্পূর্ণ নতুন, বিস্তারিত, সৃজনশীল এবং সাহিত্যমান সমৃদ্ধ বাংলা গল্প তৈরি করুন।

**দ্বিতীয় ধাপ:** গল্পটি তৈরি করার পর, গল্পের বিষয়বস্তু, চরিত্র, পরিবেশ, এবং আবেগের উপর ভিত্তি করে, প্রদত্ত "ইমেজ প্রম্পট তৈরির নির্দেশিকা" অনুসরণ করে, সেই গল্পের জন্য একটি **অত্যন্ত বিস্তারিত এবং সৃজনশীল "ইমেজ জেনারেশন প্রম্পট"** তৈরি করুন। এই ইমেজ প্রম্পটটি এমনভাবে লিখুন যেন এটি একটি ভিজ্যুয়াল আর্টিস্টকে (এআই) গল্পের মূল দৃশ্যপট ফুটিয়ে তুলতে সাহায্য করে। এই ইমেজ প্রম্পটটি অবশ্যই "গল্পের জন্য ইমেজ জেনারেশন প্রম্পট (অতি বিস্তারিত):" এই শিরোনাম দিয়ে শুরু করতে হবে এবং এটি হবে আপনার উত্তরের **শেষ অংশ**।

অনুগ্রহ করে গল্প এবং তারপর ইমেজ জেনারেশন প্রম্পটটি নিচে দিন।
"""
            
            # Get model configuration for generation settings
            temperature = self.config_loader.get_config('llm.temperature', 0.7)
            top_p = self.config_loader.get_config('llm.top_p', 0.95)
            max_tokens = self.config_loader.get_config('max_output_tokens', 2500)
            
            # Configure generation parameters for Gemini
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                top_p=top_p,
                max_output_tokens=max_tokens,
                candidate_count=1
            )
            
            # Generate content using Google Gemini API
            self.logger.info("🔍 Making API call to Google Gemini...")
            self.logger.info(f"🔍 Using model: {self.current_model_name}")
            self.logger.info(f"🔍 Prompt length: {len(prompt)} chars")
            self.logger.info(f"🔍 Generation config: temp={temperature}, top_p={top_p}, max_tokens={max_tokens}")
            
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
                self.logger.info("✅ API call completed successfully")
            except Exception as api_error:
                error_msg = f"Error generating content: {str(api_error)}"
                self.logger.error(f"❌ API call failed: {error_msg}")
                return GenerationResult(
                    story=error_msg, 
                    image_prompt=error_msg,
                    model_name=self.current_model_name or "unknown",
                    input_tokens=0,
                    output_tokens=0
                )
            
            if not response:
                error_msg = "Error: No response from Gemini model"
                self.logger.error(f"❌ {error_msg}")
                return GenerationResult(
                    story=error_msg, 
                    image_prompt=error_msg,
                    model_name=self.current_model_name or "unknown",
                    input_tokens=0,
                    output_tokens=0
                )
            
            # Check response candidates and finish reason
            if not response.candidates or len(response.candidates) == 0:
                error_msg = "Error: No candidates in response"
                self.logger.error(f"❌ {error_msg}")
                return GenerationResult(
                    story=error_msg, 
                    image_prompt=error_msg,
                    model_name=self.current_model_name or "unknown",
                    input_tokens=0,
                    output_tokens=0
                )
            
            candidate = response.candidates[0]
            self.logger.info(f"🔍 Response finish_reason: {candidate.finish_reason}")
            
            # Handle different finish reasons
            if candidate.finish_reason != 1:  # STOP = 1
                finish_reasons = {
                    0: "FINISH_REASON_UNSPECIFIED",
                    1: "STOP", 
                    2: "MAX_TOKENS",
                    3: "SAFETY",
                    4: "RECITATION", 
                    5: "OTHER"
                }
                reason_name = finish_reasons.get(candidate.finish_reason, f"Unknown ({candidate.finish_reason})")
                
                if candidate.finish_reason == 2:  # MAX_TOKENS - this is OK
                    self.logger.warning(f"⚠️ Generation stopped due to max tokens: {reason_name}")
                else:
                    error_msg = f"Error: Generation stopped due to: {reason_name}"
                    self.logger.error(f"❌ {error_msg}")
                    if candidate.safety_ratings:
                        self.logger.error(f"Safety ratings: {candidate.safety_ratings}")
                    return GenerationResult(
                        story=error_msg,
                        image_prompt=error_msg,
                        model_name=self.current_model_name or "unknown",
                        input_tokens=0,
                        output_tokens=0
                    )
                    
            # Try to get text content
            try:
                generated_text = response.text
                self.logger.info(f"✅ Generated text length: {len(generated_text)} chars")
            except Exception as text_error:
                # Try alternative methods to get text
                try:
                    if candidate.content and candidate.content.parts:
                        generated_text = "".join([part.text for part in candidate.content.parts if part.text])
                        self.logger.info(f"✅ Got text via parts: {len(generated_text)} chars")
                    else:
                        error_msg = f"Error accessing response text: {str(text_error)}"
                        self.logger.error(f"❌ {error_msg}")
                        return GenerationResult(
                            story=error_msg,
                            image_prompt=error_msg,
                            model_name=self.current_model_name or "unknown",
                            input_tokens=0,
                            output_tokens=0
                        )
                except Exception as fallback_error:
                    error_msg = f"Error accessing response text (fallback failed): {str(fallback_error)}"
                    self.logger.error(f"❌ {error_msg}")
                    return GenerationResult(
                        story=error_msg,
                        image_prompt=error_msg,
                        model_name=self.current_model_name or "unknown",
                        input_tokens=0,
                        output_tokens=0
                    )
            
            if not generated_text or len(generated_text.strip()) == 0:
                error_msg = "Error: Empty response from Gemini model"
                self.logger.error(f"❌ {error_msg}")
                return GenerationResult(
                    story=error_msg, 
                    image_prompt=error_msg,
                    model_name=self.current_model_name or "unknown",
                    input_tokens=0,
                    output_tokens=0
                )
            
            # Extract token usage information (Gemini API provides this)
            input_tokens = response.usage_metadata.prompt_token_count if hasattr(response, 'usage_metadata') else 0
            output_tokens = response.usage_metadata.candidates_token_count if hasattr(response, 'usage_metadata') else 0
            
            story_part = ""
            image_prompt_part = ""
            
            # Split the response into story and image prompt
            # Try different possible markers
            markers = [
                "গল্পের জন্য ইমেজ জেনারেশন প্রম্পট (অতি বিস্তারিত):",
                "Image Prompt:",
                "**Image Prompt:**",
                "ছবির বর্ণনা:",
                "ইমেজ প্রম্পট:"
            ]
            
            found_marker = False
            for marker in markers:
                if marker in generated_text:
                    parts = generated_text.split(marker, 1)
                    story_part = parts[0].strip()
                    if len(parts) > 1:
                        image_prompt_part = parts[1].strip()
                    found_marker = True
                    break
            
            if not found_marker:
                # If no marker found, treat whole response as story
                story_part = generated_text.strip()
                image_prompt_part = "Auto-generated: A visual representation of the story scene with characters and setting as described."
            
            # Clean up the story part by removing common prefixes
            prefixes_to_remove = [': ', ':\n', '## ', '# ', '*', '**']
            for prefix in prefixes_to_remove:
                if story_part.startswith(prefix):
                    story_part = story_part[len(prefix):].strip()
                    break
                
            return GenerationResult(
                story=story_part,
                image_prompt=image_prompt_part,
                model_name=self.current_model_name or "unknown",
                input_tokens=input_tokens,
                output_tokens=output_tokens
            )
            
        except Exception as e:
            error_msg = f"Error generating content: {str(e)}"
            self.logger.error(error_msg)
            return GenerationResult(
                story=error_msg, 
                image_prompt=error_msg,
                model_name=self.current_model_name or "unknown",
                input_tokens=0,
                output_tokens=0
            ) 

    def reinitialize_with_new_api_key(self) -> bool:
        """Reinitialize the LLM handler with a new API key from environment.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Reload environment variables to get updated API key
            load_dotenv(override=True)  # override=True forces reload
            new_api_key = os.getenv("GOOGLE_API_KEY") or "AIzaSyDGElGGXznGOgedgk-FIzZJ9ffmC4R24yc"
            
            if not new_api_key:
                self.logger.error("No Google API key found in environment")
                return False
                
            if new_api_key == self.api_key:
                self.logger.info("API key unchanged, no reinitalization needed")
                return True
                
            self.logger.info("Reinitializing LLM handler with new Google API key")
            self.api_key = new_api_key
            
            # Reconfigure Google Gemini API
            genai.configure(api_key=self.api_key)
            
            # Update model name if needed
            self.current_model_name = self.config_loader.get_config('model_name', 'gemini-2.5-pro')
            
            # Reinitialize the Gemini model
            self.model = genai.GenerativeModel(self.current_model_name)
            
            self.logger.info("LLM handler successfully reinitialized with new Google API key")
            return True
            
        except Exception as e:
            self.logger.error(f"Error reinitializing LLM handler: {e}")
            return False

    def generate_caption_from_image(
        self,
        image_data: bytes,
        character_name: str,
        persona_context: str,
        output_format: str,
        tone: str = "neutral",
        length: int = 100,
        example_text: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        top_k: Optional[int] = None,
        max_retries: int = 3,
        retry_delay: int = 60
    ) -> CaptionGenerationResult:
        """Generate a caption using Google Gemini 2.5 Pro with multimodal vision capabilities.
        
        Args:
            image_data (bytes): The image data
            character_name (str): Name of the character persona to use
            persona_context (str): Character persona context
            output_format (str): Desired output format (e.g., "Short Caption", "Poem")
            tone (str): Desired tone (e.g., "humorous", "formal")
            length (int): Approximate desired length in words
            example_text (str, optional): Example text for few-shot prompting
            temperature (float, optional): Override default temperature
            top_p (float, optional): Override default top_p
            top_k (int, optional): Override default top_k
            
        Returns:
            CaptionGenerationResult: Named tuple with caption and metadata
        """
        start_time = time.time()
        
        if not self.model:
            return CaptionGenerationResult(
                caption="Error: Model not initialized",
                model_name=self.current_model_name or "unknown",
                input_tokens=0,
                output_tokens=0,
                generation_time_ms=(time.time() - start_time) * 1000
            )
            
        try:
            # Truncate persona for better token efficiency
            truncated_persona = self._truncate_persona_for_caption(persona_context, max_words=200)
            
            # Build multimodal caption generation prompt
            prompt = f"""**আপনার ভূমিকা (Your Role):**
আপনি "{character_name}" এর পারসোনা ধারণকারী একজন অত্যন্ত প্রতিভাবান লেখক।

**{character_name} এর পারসোনা:**
{truncated_persona}

**আপনার কাজ:**
উপরের ছবিটি দেখে, {character_name} এর পারসোনা অনুসরণ করে, একটি সৃজনশীল {output_format} তৈরি করুন যা {tone} টোনে লেখা এবং প্রায় {length} শব্দের হবে।

অনুগ্রহ করে শুধুমাত্র {output_format}টি দিন, অতিরিক্ত ব্যাখ্যা ছাড়াই।"""
            
            if example_text:
                prompt += f"\n\n**উদাহরণ (Example for style reference):**\n{example_text}"
            
            # Get caption generation settings from config
            caption_config = self.config_loader.get_config('caption_generation', {})
            temp = temperature or caption_config.get('default_settings', {}).get('temperature', 0.7)
            tp = top_p or caption_config.get('default_settings', {}).get('top_p', 0.9)
            max_tokens = caption_config.get('default_settings', {}).get('max_output_tokens', 1000)
            
            # Configure generation parameters for Gemini
            generation_config = genai.types.GenerationConfig(
                temperature=temp,
                top_p=tp,
                max_output_tokens=max_tokens,
                candidate_count=1
            )
            
            # Convert image data to PIL Image for Gemini
            from PIL import Image
            import io
            
            # Create PIL Image from bytes
            image = Image.open(io.BytesIO(image_data))
            
            # Generate caption using multimodal Gemini capabilities
            response = self.model.generate_content(
                [prompt, image],
                generation_config=generation_config
            )
            
            if not response or not response.text:
                return CaptionGenerationResult(
                    caption="Error: No response from Gemini model",
                    model_name=self.current_model_name,
                    input_tokens=0,
                    output_tokens=0,
                    generation_time_ms=(time.time() - start_time) * 1000
                )
                
            generated_caption = response.text.strip()
            
            # Extract token usage information (Gemini API provides this)
            input_tokens = response.usage_metadata.prompt_token_count if hasattr(response, 'usage_metadata') else 0
            output_tokens = response.usage_metadata.candidates_token_count if hasattr(response, 'usage_metadata') else 0
            
            generation_time = (time.time() - start_time) * 1000
            
            return CaptionGenerationResult(
                caption=generated_caption,
                model_name=self.current_model_name,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                generation_time_ms=generation_time
            )
                
        except Exception as e:
            error_msg = f"Error generating caption: {str(e)}"
            self.logger.error(error_msg)
            return CaptionGenerationResult(
                caption=error_msg,
                model_name=self.current_model_name or "unknown",
                input_tokens=0,
                output_tokens=0,
                generation_time_ms=(time.time() - start_time) * 1000
            )
    
    def _build_caption_prompt(
        self,
        character_name: str,
        persona_context: str,
        output_format: str,
        tone: str,
        length: int,
        example_text: Optional[str] = None
    ) -> str:
        """Build the prompt for caption generation based on character and parameters."""
        
        # Format-specific instructions
        format_instructions = {
            "Short Caption": "একটি সংক্ষিপ্ত এবং আকর্ষণীয় ক্যাপশন তৈরি করুন যা ছবির মূল বিষয়বস্তু ও আবেগকে ধরে রাখে।",
            "Descriptive Paragraph": "ছবিটির একটি বিস্তারিত এবং প্রাণবন্ত বর্ণনা দিন যা পাঠককে ছবির মধ্যে নিয়ে যায়।",
            "Short Story": "ছবিটিকে কেন্দ্র করে একটি সংক্ষিপ্ত গল্প তৈরি করুন যা ছবির পরিস্থিতি ও চরিত্রদের জীবন্ত করে তোলে।",
            "Poem": "ছবিটির অনুপ্রেরণায় একটি কবিতা রচনা করুন যা ছবির সৌন্দর্য ও আবেগকে কাব্যিক ভাষায় প্রকাশ করে।",
            "Marketing Snippet": "ছবিটিকে কেন্দ্র করে একটি আকর্ষণীয় মার্কেটিং বার্তা তৈরি করুন যা দর্শকদের আগ্রহী করে তুলবে।",
            "Product Description": "ছবিতে দেখানো পণ্য বা বিষয়ের একটি বিস্তারিত এবং আকর্ষণীয় বর্ণনা দিন।"
        }
        
        # Tone-specific instructions
        tone_instructions = {
            "neutral": "একটি নিরপেক্ষ এবং সুষম ভঙ্গিতে",
            "humorous": "একটি হাস্যরসাত্মক এবং মজার ভঙ্গিতে",
            "formal": "একটি আনুষ্ঠানিক এবং গম্ভীর ভঙ্গিতে",
            "mysterious": "একটি রহস্যময় এবং গভীর ভঙ্গিতে",
            "optimistic": "একটি আশাবাদী এবং উৎসাহব্যঞ্জক ভঙ্গিতে",
            "casual": "একটি অনানুষ্ঠানিক এবং বন্ধুত্বপূর্ণ ভঙ্গিতে"
        }
        
        prompt = f"""**আপনার ভূমিকা (Your Role):**
আপনি "{character_name}" এর পারসোনা ধারণকারী একজন অত্যন্ত প্রতিভাবান লেখক। আপনার লেখার প্রতিটি শব্দে যেন {character_name} এর চরিত্রের বৈশিষ্ট্য, দৃষ্টিভঙ্গি এবং লেখার ধরন ফুটে ওঠে।

**কঠোর নির্দেশাবলী (Strict Instructions):**

1. **চরিত্রায়ণ ({character_name}'s Characterization):** নিচের "{character_name} এর পারসোনা" অংশ থেকে {character_name} এর চারিত্রিক বৈশিষ্ট্য, মানসিক গঠন, জীবনদর্শন, আচরণ এবং বাচনভঙ্গি গভীরভাবে আত্মস্থ করুন।

2. **আউটপুট ফরম্যাট:** {format_instructions.get(output_format, format_instructions["Short Caption"])}

3. **টোন ও ভঙ্গি:** {tone_instructions.get(tone, tone_instructions["neutral"])} লিখুন।

4. **দৈর্ঘ্য:** আনুমানিক {length} শব্দের মধ্যে রাখার চেষ্টা করুন।

5. **ভাষা:** অবশ্যই প্রাঞ্জল, সাহিত্যিক মানসম্পন্ন বাংলায় লিখতে হবে।

6. **মৌলিকত্ব:** সম্পূর্ণ মৌলিক এবং সৃজনশীল কন্টেন্ট তৈরি করুন।

---
**{character_name} এর পারসোনা:**
{persona_context}
---"""

        # Add example text if provided
        if example_text:
            prompt += f"""
**উদাহরণ (Example for style reference):**
{example_text}
---"""

        prompt += f"""
**আপনার কাজ (Your Task):**
উপরের ছবিটি দেখে, {character_name} এর পারসোনা অনুসরণ করে, নির্দিষ্ট আউটপুট ফরম্যাট ও টোনে একটি {output_format} তৈরি করুন।

অনুগ্রহ করে শুধুমাত্র চূড়ান্ত {output_format}টি দিন, অতিরিক্ত ব্যাখ্যা বা মন্তব্য ছাড়াই।"""

        return prompt

    def _truncate_persona_for_caption(self, persona_context: str, max_words: int = 200) -> str:
        """Truncate persona context to reduce token usage for caption generation.
        
        Args:
            persona_context (str): Full persona context
            max_words (int): Maximum number of words to keep
            
        Returns:
            str: Truncated persona context with key characteristics
        """
        if not persona_context:
            return ""
            
        words = persona_context.split()
        if len(words) <= max_words:
            return persona_context
            
        # Try to find key sections that describe the character's essence
        lines = persona_context.split('\n')
        key_lines = []
        word_count = 0
        
        # Prioritize lines that contain character descriptions
        priority_keywords = ['চরিত্র', 'ব্যক্তিত্ব', 'স্বভাব', 'বৈশিষ্ট্য', 'দর্শন', 'মানসিকতা', 'আচরণ', 'ভাষা', 'শৈলী']
        
        # First pass: collect high-priority lines
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            line_words = len(line.split())
            if word_count + line_words <= max_words:
                if any(keyword in line for keyword in priority_keywords):
                    key_lines.append(line)
                    word_count += line_words
            else:
                break
        
        # Second pass: fill remaining space with other important lines
        for line in lines:
            line = line.strip()
            if line and line not in key_lines:
                line_words = len(line.split())
                if word_count + line_words <= max_words:
                    key_lines.append(line)
                    word_count += line_words
                else:
                    break
        
        # If still too long, truncate to word limit
        truncated = '\n'.join(key_lines)
        if len(truncated.split()) > max_words:
            truncated = ' '.join(truncated.split()[:max_words]) + '...'
            
        return truncated

    def generate_image(self, prompt: str, quality: str = "high", size: str = "1024x1024") -> ImageGenerationResult:
        """Generate an image using Pollinations.ai with Flux.1-dev model (unchanged from original).
        
        Args:
            prompt (str): The image generation prompt
            quality (str): Quality setting (standard, high, ultra)
            size (str): Image size (512x512, 1024x1024, 1024x1792)
            
        Returns:
            ImageGenerationResult: Named tuple with image data and metadata
        """
        start_time = time.time()
        
        try:
            # Enhanced prompt processing for better quality with Flux.1-dev
            enhanced_prompt = self._enhance_flux_prompt(prompt, quality)
            self.logger.info(f"Generating image with Pollinations.ai Flux.1-dev: {enhanced_prompt[:100]}...")
            self.logger.info(f"Settings: quality={quality}, size={size}")
            
            # Try Pollinations.ai with Flux.1-dev model
            image_data = self._generate_with_pollinations_flux(enhanced_prompt, quality, size)
            
            if image_data:
                generation_time = (time.time() - start_time) * 1000
                self.logger.info(f"Successfully generated image using Pollinations.ai Flux.1-dev")
                
                return ImageGenerationResult(
                    image_data=image_data,
                    model_name="pollinations-flux-1-dev",
                    prompt_used=enhanced_prompt,
                    generation_time_ms=generation_time
                )
            
            # Fallback to enhanced placeholder if service fails
            return self._generate_enhanced_placeholder(prompt, quality, size, start_time)
            
        except Exception as e:
            self.logger.error(f"Image generation failed: {str(e)}")
            return self._generate_enhanced_placeholder(prompt, quality, size, start_time)

    def _enhance_flux_prompt(self, prompt: str, quality: str) -> str:
        """Enhance prompts specifically for Flux.1-dev model for better results."""
        
        # Quality-specific enhancements for Flux.1-dev
        quality_terms = {
            "standard": "detailed, clear, well-composed",
            "high": "high quality, detailed, professional, sharp focus, 8k resolution",
            "ultra": "masterpiece, ultra high quality, extremely detailed, professional photography, 8k resolution, award-winning, cinematic masterpiece, hyperrealistic, perfect composition"
        }
        
        # Flux.1-dev specific style enhancements based on quality
        if quality == "ultra":
            flux_enhancers = [
                "photorealistic",
                "cinematic lighting", 
                "detailed textures",
                "vibrant colors",
                "sharp focus",
                "professional composition",
                "studio lighting",
                "perfect exposure",
                "highly detailed"
            ]
        elif quality == "high":
            flux_enhancers = [
                "photorealistic",
                "cinematic lighting", 
                "detailed textures",
                "vibrant colors",
                "sharp focus",
                "professional composition"
            ]
        else:
            flux_enhancers = [
                "photorealistic",
                "good lighting", 
                "detailed",
                "clear focus"
            ]
        
        # Build enhanced prompt
        enhanced = f"{quality_terms.get(quality, quality_terms['high'])}, "
        
        # Add more enhancers for ultra quality
        if quality == "ultra":
            enhanced += f"{', '.join(flux_enhancers[:6])}, "
        else:
            enhanced += f"{', '.join(flux_enhancers[:3])}, "
            
        enhanced += prompt
        
        # Add quality-specific endings
        if quality == "ultra":
            enhanced += ", highly detailed, best quality, professional grade, museum quality"
        elif quality == "high":
            enhanced += ", highly detailed, best quality"
        else:
            enhanced += ", detailed, good quality"
        
        return enhanced

    def _generate_with_pollinations_flux(self, prompt: str, quality: str, size: str) -> Optional[str]:
        """Generate image using Pollinations.ai with Flux.1-dev model."""
        try:
            # Pollinations.ai API with Flux.1-dev model
            # Parse size for API
            width, height = size.split('x')
            
            # Pollinations.ai endpoint with Flux.1-dev
            url = "https://image.pollinations.ai/prompt/"
            
            # URL encode the prompt and add Flux.1-dev specific parameters
            import urllib.parse
            encoded_prompt = urllib.parse.quote(prompt)
            
            # Construct the full URL with Flux.1-dev parameters
            full_url = f"{url}{encoded_prompt}?model=flux&width={width}&height={height}&enhance=true"
            
            # Add quality-specific parameters
            if quality == "ultra":
                full_url += "&steps=50&cfg=7.5"
            elif quality == "high": 
                full_url += "&steps=30&cfg=7.0"
            else:
                full_url += "&steps=20&cfg=6.5"
            
            self.logger.info(f"Calling Pollinations.ai Flux.1-dev API: {full_url[:150]}...")
            
            # Make request with timeout
            response = requests.get(full_url, timeout=60)
            
            if response.status_code == 200:
                # Convert image to base64
                image_data = base64.b64encode(response.content).decode('utf-8')
                self.logger.info(f"Pollinations.ai Flux.1-dev response: {len(image_data)} characters")
                return image_data
            else:
                self.logger.error(f"Pollinations.ai Flux.1-dev API error: {response.status_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"Pollinations.ai Flux.1-dev generation failed: {str(e)}")
            return None

    def _generate_enhanced_placeholder(self, prompt: str, quality: str, size: str, start_time: float) -> ImageGenerationResult:
        """Generate an enhanced placeholder with GPT-OSS-120B-generated description when real generation fails."""
        try:
            # Use GPT-OSS-120B to generate a detailed visual description
            description_prompt = f"Create a detailed, vivid description of this image concept: {prompt}. Describe colors, lighting, composition, mood, and visual details in 2-3 sentences."
            
            ai_description = f"A detailed visualization of: {prompt}"
            
            # Try to get AI description from GPT-OSS-120B
            if self.model:
                try:
                    headers = {
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "https://lekhok.ai",
                        "X-Title": "KarigorAI Lekhok",
                        "Content-Type": "application/json"
                    }
                    
                    data = {
                        "model": self.current_model_name,
                        "messages": [
                            {
                                "role": "user",
                                "content": description_prompt
                            }
                        ],
                        "temperature": 0.7,
                        "max_tokens": 150
                    }
                    
                    response = requests.post(
                        self.api_url,
                        headers=headers,
                        data=json.dumps(data),
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        response_data = response.json()
                        if 'choices' in response_data and response_data['choices']:
                            ai_description = response_data['choices'][0]['message']['content'].strip()
                except Exception:
                    pass  # Use fallback description
            
            # Create enhanced placeholder image data (SVG with gradient and details)
            width, height = size.split('x')
            
            # Generate a beautiful gradient placeholder with AI description
            placeholder_svg = f'''<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                        <stop offset="100%" style="stop-color:#764ba2;stop-opacity:1" />
                    </linearGradient>
                </defs>
                <rect width="100%" height="100%" fill="url(#grad)"/>
                <text x="50%" y="40%" text-anchor="middle" fill="white" font-family="Arial" font-size="24" font-weight="bold">🎨 GPT-OSS-120B Enhanced</text>
                <text x="50%" y="55%" text-anchor="middle" fill="white" font-family="Arial" font-size="16">AI-Generated Description</text>
                <text x="50%" y="75%" text-anchor="middle" fill="rgba(255,255,255,0.8)" font-family="Arial" font-size="12">Powered by OpenRouter</text>
            </svg>'''
            
            # Convert SVG to base64
            placeholder_data = base64.b64encode(placeholder_svg.encode('utf-8')).decode('utf-8')
            
            generation_time = (time.time() - start_time) * 1000
            
            return ImageGenerationResult(
                image_data=placeholder_data,
                model_name="gpt-oss-120b-enhanced-placeholder", 
                prompt_used=f"Enhanced: {ai_description}",
                generation_time_ms=generation_time
            )
            
        except Exception as e:
            self.logger.error(f"Enhanced placeholder generation failed: {str(e)}")
            # Simple fallback
            generation_time = (time.time() - start_time) * 1000
            simple_placeholder = base64.b64encode(b'<svg width="1024" height="1024" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#667eea"/><text x="50%" y="50%" text-anchor="middle" fill="white" font-size="20">GPT-OSS-120B Image</text></svg>').decode('utf-8')
            
            return ImageGenerationResult(
                image_data=simple_placeholder,
                model_name="gpt-oss-120b-fallback",
                prompt_used=prompt,
                generation_time_ms=generation_time
            )

    def _generate_with_pollinations_enhanced(self, prompt: str, size: str, quality: str) -> tuple[str, str]:
        """Disabled - not using Pollinations.ai anymore."""
        return None, None

    def _generate_with_leonardo(self, prompt: str, size: str, quality: str) -> tuple[str, str]:
        """Disabled - not using Leonardo.ai anymore.""" 
        return None, None

    def _generate_with_huggingface_enhanced(self, prompt: str, size: str, quality: str) -> tuple[str, str]:
        """Disabled - not using Hugging Face anymore."""
        return None, None

    def _generate_with_stability_ai(self, prompt: str, size: str, quality: str) -> tuple[str, str]:
        """Disabled - not using Stability AI anymore."""
        return None, None

    def _generate_placeholder_image(self, prompt: str, size: str) -> tuple[str, str]:
        """Generate an enhanced placeholder image with text."""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import io
            
            # Parse size
            width, height = map(int, size.split('x')) if 'x' in size else (1024, 1024)
            
            # Create image
            img = Image.new('RGB', (width, height), color='#f0f0f0')
            draw = ImageDraw.Draw(img)
            
            # Try to use a font, fallback to default
            try:
                font_size = min(width, height) // 20
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            # Add text
            text_lines = [
                "🎨 AI Image Generation",
                "",
                f"Prompt: {prompt[:50]}{'...' if len(prompt) > 50 else ''}",
                "",
                f"Size: {size}",
                "",
                "⚠️ Using placeholder",
                "Configure API keys for real generation"
            ]
            
            # Calculate text positioning
            y_offset = height // 4
            line_height = font_size + 10 if hasattr(font, 'size') else 20
            
            for line in text_lines:
                if line:  # Skip empty lines
                    bbox = draw.textbbox((0, 0), line, font=font)
                    text_width = bbox[2] - bbox[0]
                    x = (width - text_width) // 2
                    draw.text((x, y_offset), line, fill='#666666', font=font)
                y_offset += line_height
            
            # Add border
            draw.rectangle([0, 0, width-1, height-1], outline='#cccccc', width=2)
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            return image_data, "enhanced-placeholder"
            
        except Exception as e:
            self.logger.warning(f"Enhanced placeholder generation failed: {e}")
            # Fallback to simple placeholder
            simple_placeholder = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            return simple_placeholder, "simple-placeholder" 