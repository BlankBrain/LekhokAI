"""Content Type Definitions and Configuration for Multi-Content Generation System"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any

class ContentType(Enum):
    """Supported content types for generation"""
    STORY = "story"
    POLITICAL_POST = "political_post"
    MARKETING_MATERIAL = "marketing_material"
    SOCIAL_MEDIA_POST = "social_media_post"
    BLOG_ARTICLE = "blog_article"
    SPEECH = "speech"
    PRESS_RELEASE = "press_release"
    CAMPAIGN_MESSAGE = "campaign_message"

@dataclass
class ContentConfig:
    """Configuration for each content type"""
    template_name: str
    requires_image: bool
    primary_language: str  # 'bengali', 'english', or 'both'
    max_tokens: int
    min_tokens: Optional[int] = None
    platforms: Optional[list] = None
    additional_params: Optional[Dict[str, Any]] = None

# Content Type Configurations
CONTENT_CONFIGS = {
    ContentType.STORY: ContentConfig(
        template_name="creative_storytelling_template",
        requires_image=True,
        primary_language="bengali",
        max_tokens=4096,
        min_tokens=500,
        additional_params={"description": "Creative storytelling with character personas"}
    ),
    
    ContentType.POLITICAL_POST: ContentConfig(
        template_name="political_content_template",
        requires_image=False,
        primary_language="bengali",
        max_tokens=1500,
        min_tokens=200,
        platforms=["facebook", "twitter", "instagram"],
        additional_params={
            "description": "Political messages and policy communications",
            "include_hashtags": True,
            "include_call_to_action": True
        }
    ),
    
    ContentType.MARKETING_MATERIAL: ContentConfig(
        template_name="marketing_template",
        requires_image=True,
        primary_language="both",
        max_tokens=2000,
        min_tokens=300,
        additional_params={
            "description": "Marketing content and promotional materials",
            "include_benefits": True,
            "include_testimonials": False,
            "include_pricing": False
        }
    ),
    
    ContentType.SOCIAL_MEDIA_POST: ContentConfig(
        template_name="social_media_template",
        requires_image=True,
        primary_language="bengali",
        max_tokens=500,
        min_tokens=50,
        platforms=["facebook", "instagram", "twitter", "linkedin"],
        additional_params={
            "description": "Social media posts with engagement optimization"
        }
    ),
    
    ContentType.BLOG_ARTICLE: ContentConfig(
        template_name="blog_article_template",
        requires_image=True,
        primary_language="both",
        max_tokens=3000,
        min_tokens=800,
        additional_params={
            "description": "In-depth blog articles and thought leadership",
            "include_sections": True,
            "include_conclusion": True,
            "seo_optimized": True
        }
    ),
    
    ContentType.SPEECH: ContentConfig(
        template_name="speech_template",
        requires_image=False,
        primary_language="bengali",
        max_tokens=2500,
        min_tokens=500,
        additional_params={
            "description": "Formal speeches and public addresses",
            "audience_type": "general",
            "duration_minutes": 10,
            "include_opening": True,
            "include_closing": True
        }
    ),
    
    ContentType.PRESS_RELEASE: ContentConfig(
        template_name="press_release_template",
        requires_image=False,
        primary_language="both",
        max_tokens=1000,
        min_tokens=300,
        additional_params={
            "description": "Official press releases and announcements",
            "format": "standard",
            "include_quotes": True,
            "include_contact": True
        }
    ),
    
    ContentType.CAMPAIGN_MESSAGE: ContentConfig(
        template_name="campaign_message_template",
        requires_image=True,
        primary_language="bengali",
        max_tokens=800,
        min_tokens=200,
        platforms=["sms", "whatsapp", "facebook"],
        additional_params={
            "description": "Campaign messages and mobilization content",
            "urgency_level": "medium",
            "include_donation_link": False
        }
    )
}

def get_content_config(content_type: ContentType) -> ContentConfig:
    """Get configuration for a specific content type"""
    return CONTENT_CONFIGS.get(content_type, CONTENT_CONFIGS[ContentType.STORY])

def is_valid_content_type(content_type_str: str) -> bool:
    """Check if a string represents a valid content type"""
    try:
        ContentType(content_type_str)
        return True
    except ValueError:
        return False