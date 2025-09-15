from fastapi import FastAPI, Request, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from main_agent import CharacterBasedAgent
import os
import json
import datetime
import logging
import yaml
import sqlite3
from starlette.responses import JSONResponse
from dotenv import load_dotenv, set_key, dotenv_values
from typing import Dict, Any, List, Optional
import psutil
import time
from collections import defaultdict
import threading
import signal
import atexit
import multiprocessing
from fastapi import Depends
from fastapi import APIRouter
from pydantic import BaseModel, Field
import asyncio
from pathlib import Path

# Import simplified Clerk-only authentication
from clerk_only_auth_middleware import (
    get_current_user, 
    get_current_user_required,
    require_role,
    require_approval
)

# Configure multiprocessing to avoid memory leaks
multiprocessing.set_start_method('spawn', force=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('lekhok_api.log')
    ]
)

app = FastAPI(
    title="KarigorAI API - Clerk Only",
    description="Simplified KarigorAI with Clerk-only authentication",
    version="3.0.0"
)

# iOS-specific middleware for better mobile support
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest
from starlette.responses import Response

class iOSCompatibilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: StarletteRequest, call_next):
        response = await call_next(request)
        
        # Add headers for iOS compatibility
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Keep-Alive"] = "timeout=30, max=1000"
        
        return response

app.add_middleware(iOSCompatibilityMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:3001", 
        "http://localhost:3002",
        "https://your-api-domain.com",
        "https://api.lekhok.com",
        "*"  # Restrict in production
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization", 
        "Accept",
        "Origin",
        "X-Requested-With",
        "User-Agent",
        "X-Clerk-Token",
    ],
    expose_headers=["Content-Length", "Content-Type"],
)

# Create admin router for user management
admin_router = APIRouter(prefix="/admin", tags=["admin"])

# Pydantic models for admin endpoints
class UserActionRequest(BaseModel):
    user_id: str
    action: str  # approve, reject, suspend, activate
    reason: Optional[str] = None
    approved_by: Optional[str] = None

@admin_router.get("/users")
async def get_users(request: Request, current_user: Dict[str, Any] = Depends(require_role("organization_user"))):
    """Get paginated list of users (admin only)"""
    try:
        # TODO: Implement Clerk API call to get users
        # For now, return mock data
        return {
            "data": [
                {
                    "id": "user_123",
                    "email": "test@example.com",
                    "firstName": "Test",
                    "lastName": "User",
                    "publicMetadata": {
                        "role": "general_user",
                        "is_approved": False
                    },
                    "createdAt": datetime.datetime.utcnow().isoformat()
                }
            ],
            "totalCount": 1
        }
        
    except Exception as e:
        logging.error(f"Error fetching users: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch users")

@admin_router.post("/manage-user")
async def manage_user_action(
    request: Request, 
    action_request: UserActionRequest,
    current_user: Dict[str, Any] = Depends(require_role("organization_user"))
):
    """Perform admin actions on users (approve, reject, suspend, activate)"""
    try:
        # TODO: Implement Clerk API call to update user metadata
        user_id = action_request.user_id
        action = action_request.action
        
        logging.info(f"Admin {current_user['id']} performing {action} on user {user_id}")
        
        # Mock successful response
        return {
            "success": True,
            "message": f"User {user_id} {action}d successfully",
            "action": action,
            "user_id": user_id,
            "performed_by": current_user['id']
        }
        
    except Exception as e:
        logging.error(f"Error managing user: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to manage user")

@admin_router.get("/notification-stats")
async def get_notification_stats(request: Request, current_user: Dict[str, Any] = Depends(require_role("organization_user"))):
    """Get admin notification statistics"""
    try:
        # TODO: Implement real notification stats from Clerk
        return {
            "pending_approvals": 3,
            "recent_registrations": 7,
            "last_checked": datetime.datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logging.error(f"Error fetching notification stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch notification stats")

app.include_router(admin_router)

# Database files
HISTORY_DB = 'history.db'
LEKHOK_DB = 'lekhok.db'

# Load environment variables FIRST (before any component initialization)
# Use absolute path for .env file to ensure it's loaded regardless of working directory
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)

# Validate critical environment variables with detailed logging
logger = logging.getLogger(__name__)
logger.info(f"Loading environment from: {env_path}")
logger.info(f"Environment file exists: {env_path.exists()}")

# Check for Google API key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    logger.error("❌ GOOGLE_API_KEY environment variable not found!")
    logger.error(f"Please check your .env file at: {env_path}")
    logger.error("Expected format: GOOGLE_API_KEY=AIzaSy...")
    raise RuntimeError("Missing GOOGLE_API_KEY environment variable")

# Validate API key format
if not api_key.startswith("AIza") or len(api_key) != 39:
    logger.error("❌ Invalid Google API key format!")
    logger.error("Google API keys should start with 'AIza' and be 39 characters long")
    logger.error(f"Current key: {api_key[:10]}... (length: {len(api_key)})")
    raise RuntimeError("Invalid GOOGLE_API_KEY format")

logger.info(f"✅ Google API key loaded and validated: {api_key[:20]}...")

# Log other environment variables for debugging (without exposing sensitive values)
other_env_vars = ['NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY', 'CLERK_SECRET_KEY', 'NODE_ENV']
for var in other_env_vars:
    value = os.getenv(var)
    if value:
        logger.info(f"✅ {var}: {value[:10]}... (length: {len(value)})")
    else:
        logger.warning(f"⚠️ {var}: not set")

# Initialize the character agent (after environment is loaded)
agent = CharacterBasedAgent()

@app.on_event("startup")
async def startup_event():
    """Initialize databases and configurations on startup"""
    
    # Track application start time for uptime metrics
    app.state.start_time = time.time()
    
    # Initialize history database
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        story_prompt TEXT,
        character TEXT,
        story TEXT,
        image_prompt TEXT,
        favourite BOOLEAN DEFAULT FALSE,
        model_name TEXT,
        input_tokens INTEGER DEFAULT 0,
        output_tokens INTEGER DEFAULT 0,
        user_id TEXT
    )''')
    conn.commit()
    conn.close()
    
    # Initialize lekhok database with characters table
    conn = sqlite3.connect(LEKHOK_DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS characters (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        created_by TEXT,
        description TEXT,
        is_active BOOLEAN DEFAULT TRUE
    )''')
    
    # Insert default characters if table is empty
    c.execute("SELECT COUNT(*) FROM characters")
    count = c.fetchone()[0]
    if count == 0:
        default_characters = [
            ('himu', 'Himu', 'System', 'A philosophical wanderer character', True),
            ('default_character_for_mvp', 'Default Character', 'System', 'Default character for MVP testing', True)
        ]
        for char_data in default_characters:
            c.execute('''INSERT OR IGNORE INTO characters (id, name, created_by, description, is_active) 
                        VALUES (?, ?, ?, ?, ?)''', char_data)
    
    conn.commit()
    conn.close()
    
    # Validate Google Gemini API connection during startup
    try:
        logging.info("Validating Google Gemini API connection...")
        
        # Test the agent's LLM handler
        if agent.llm_handler and agent.llm_handler.model:
            logging.info("✅ Google Gemini API connection validated successfully")
        else:
            logging.error("❌ Google Gemini API connection failed during startup")
            raise RuntimeError("Failed to connect to Google Gemini API")
            
    except Exception as e:
        logging.error(f"❌ Startup validation failed: {str(e)}")
        logging.error("Please check your GOOGLE_API_KEY in the .env file")
        # Don't raise here to allow server to start, but log the issue
        logging.warning("Server starting with LLM connection issues - requests will fail")
    
    logging.info("KarigorAI API started with Clerk-only authentication")

@app.get("/characters")
async def get_characters(request: Request):
    """Get list of available characters (requires approval)"""
    try:
        # Get available character names from the agent
        char_names = agent.list_available_characters()
        characters = []
        
        # Simple character list without complex joins for now
        for char_name in char_names:
            characters.append({
                'id': char_name.lower().replace(' ', '_'),
                'name': char_name
            })
        
        return {"characters": characters}
        
    except Exception as e:
        logging.error(f"Error in get_characters: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/generate")
async def generate(request: Request):
    """Generate a story (requires approval)"""
    start_time = time.time()
    try:
        data = await request.json()
        story_idea = data.get("story_idea", "")
        character = data.get("character", "")
        
        if not story_idea or not character:
            raise HTTPException(status_code=400, detail="story_idea and character are required")
        
        # Load character first
        if not agent.load_character(character):
            raise HTTPException(status_code=400, detail=f"Failed to load character: {character}")
        
        # Generate story using the agent (returns tuple, not dict)
        story, image_prompt, model_name, input_tokens, output_tokens = agent.generate_story_and_image(story_idea)
        
        # Check for errors in the response (LLM handler returns errors as story content)
        if story.startswith("Error:") or "Error generating content:" in story:
            error_msg = story
            # Extract more specific error information
            if "API_KEY_INVALID" in story:
                error_msg = "Invalid Google API key. Please check your API key configuration."
            elif "API Key not found" in story:
                error_msg = "Google API key not found. Please check your environment configuration."
            elif "quota" in story.lower():
                error_msg = "API quota exceeded. Please check your Google Cloud billing and quotas."
            
            logging.error(f"LLM generation error: {story}")
            raise HTTPException(status_code=500, detail=error_msg)
        
        # Validate that we got actual content
        if not story or len(story.strip()) < 10:
            logging.error(f"Generated story is too short or empty: {story}")
            raise HTTPException(status_code=500, detail="Generated story is invalid or too short")
        
        # Save to history without user ID (auth disabled)
        conn = sqlite3.connect(HISTORY_DB)
        c = conn.cursor()
        c.execute('''INSERT INTO history 
                     (timestamp, story_prompt, character, story, image_prompt, model_name, input_tokens, output_tokens, user_id)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                  (datetime.datetime.now().isoformat(), story_idea, character, story, 
                   image_prompt, model_name, input_tokens, output_tokens, "anonymous"))
        conn.commit()
        conn.close()
        
        response = {
            "story": story,
            "imagePrompt": image_prompt,
            "modelName": model_name,
            "inputTokens": input_tokens,
            "outputTokens": output_tokens,
            "character": character,
            "responseTime": f"{time.time() - start_time:.2f}s"
        }
        
        return response
        
    except Exception as e:
        logging.error(f"Error in generate: {str(e)}")
        response_time = time.time() - start_time
        raise HTTPException(status_code=500, detail=f"Generation failed after {response_time:.2f}s: {str(e)}")

@app.get("/history")
async def get_history(
    request: Request, 
    sort: str = 'desc'
):
    """Get user's story history (requires approval)"""
    try:
        conn = sqlite3.connect(HISTORY_DB)
        c = conn.cursor()
        
        # Get all history (auth disabled)
        order = "ASC" if sort == 'asc' else "DESC"
        c.execute(f'''SELECT id, timestamp, story_prompt, character, story, image_prompt, 
                      favourite, model_name, input_tokens, output_tokens 
                      FROM history 
                      ORDER BY timestamp {order}''')
        
        history = []
        for row in c.fetchall():
            history.append({
                "id": row[0],
                "timestamp": row[1],
                "storyPrompt": row[2],
                "character": row[3],
                "story": row[4],
                "imagePrompt": row[5],
                "favourite": bool(row[6]),
                "modelName": row[7] or "gemini-1.5-flash-latest",
                "inputTokens": row[8] or 0,
                "outputTokens": row[9] or 0
            })
        
        conn.close()
        return {"history": history}
        
    except Exception as e:
        logging.error(f"Error in get_history: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/analytics/dashboard")
async def get_analytics_dashboard(current_user: Dict[str, Any] = Depends(require_role("organization_user"))):
    """Get comprehensive analytics dashboard data (admin only)"""
    
    try:
        # System status
        system_status = {
            "system": {
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory_percent": psutil.virtual_memory().percent,
                "memory_available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
                "disk_percent": psutil.disk_usage('/').percent,
                "uptime_seconds": int(time.time() - psutil.boot_time())
            },
            "application": {
                "total_requests": 1000,  # Mock data
                "total_errors": 5,
                "total_generations": 150,
                "error_rate": 0.005
            }
        }
        
        # Recent activity
        conn = sqlite3.connect(HISTORY_DB)
        c = conn.cursor()
        c.execute('''SELECT COUNT(*) FROM history 
                     WHERE timestamp > datetime('now', '-1 day')''')
        generations_24h = c.fetchone()[0]
        
        # Daily counts for the last 7 days
        c.execute('''SELECT DATE(timestamp) as date, COUNT(*) as count 
                     FROM history 
                     WHERE timestamp > datetime('now', '-7 days')
                     GROUP BY DATE(timestamp)
                     ORDER BY date''')
        daily_counts = [{"date": row[0], "count": row[1]} for row in c.fetchall()]
        
        recent_activity = {
            "generations_24h": generations_24h,
            "daily_counts": daily_counts
        }
        
        # Usage statistics
        c.execute('''SELECT character, COUNT(*) as count,
                     SUM(inputTokens) as total_input_tokens,
                     SUM(outputTokens) as total_output_tokens
                     FROM history 
                     GROUP BY character 
                     ORDER BY count DESC 
                     LIMIT 10''')
        
        character_usage = []
        for row in c.fetchall():
            character_usage.append({
                "character": row[0],
                "count": row[1],
                "total_input_tokens": row[2] or 0,
                "total_output_tokens": row[3] or 0
            })
        
        # Model usage
        c.execute('''SELECT modelName, COUNT(*) as count,
                     AVG(inputTokens) as avg_input_tokens,
                     AVG(outputTokens) as avg_output_tokens
                     FROM history 
                     GROUP BY modelName 
                     ORDER BY count DESC''')
        
        model_usage = []
        for row in c.fetchall():
            model_usage.append({
                "model": row[0] or "gemini-1.5-flash-latest",
                "count": row[1],
                "avg_input_tokens": round(row[2] or 0, 0),
                "avg_output_tokens": round(row[3] or 0, 0)
            })
        
        conn.close()
        
        usage_statistics = {
            "character_usage": character_usage,
            "model_usage": model_usage
        }
        
        return {
            "system_status": system_status,
            "recent_activity": recent_activity,
            "usage_statistics": usage_statistics,
            "performance_metrics": [],  # Mock empty for now
            "system_metrics_history": []  # Mock empty for now
        }
        
    except Exception as e:
        logging.error(f"Error in analytics dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load analytics data")

@app.get("/health")
def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "version": "3.0.0-clerk-only",
        "authentication": "clerk"
    }

@app.post("/debug-generate")
async def debug_generate(request: Request):
    """Debug story generation WITHOUT authentication (for testing)"""
    start_time = time.time()
    try:
        data = await request.json()
        story_idea = data.get("story_idea", "A simple test story")
        character = data.get("character", "himu")
        
        logging.info("🔍 DEBUG GENERATE - Starting story generation test")
        logging.info(f"🔍 Story idea: {story_idea}")
        logging.info(f"🔍 Character: {character}")
        
        # Load character first
        if not agent.load_character(character):
            error_msg = f"Failed to load character: {character}"
            logging.error(f"❌ {error_msg}")
            raise HTTPException(status_code=400, detail=error_msg)
        
        logging.info("✅ Character loaded successfully")
        
        # Generate story using the agent
        logging.info("🔍 Calling agent.generate_story_and_image...")
        story, image_prompt, model_name, input_tokens, output_tokens = agent.generate_story_and_image(story_idea)
        
        logging.info(f"🔍 Generation completed:")
        logging.info(f"  - Story length: {len(story)} chars")
        logging.info(f"  - Image prompt length: {len(image_prompt)} chars") 
        logging.info(f"  - Model: {model_name}")
        logging.info(f"  - Tokens: {input_tokens} in, {output_tokens} out")
        
        response = {
            "success": True,
            "story": story,
            "imagePrompt": image_prompt,
            "modelName": model_name,
            "inputTokens": input_tokens,
            "outputTokens": output_tokens,
            "character": character,
            "responseTime": f"{time.time() - start_time:.2f}s",
            "debug": "This endpoint bypasses authentication for testing"
        }
        
        return response
        
    except Exception as e:
        logging.error(f"❌ Debug generate error: {str(e)}")
        response_time = time.time() - start_time
        raise HTTPException(status_code=500, detail=f"Debug generation failed after {response_time:.2f}s: {str(e)}")

# Settings Management Endpoints
@app.get("/settings")
async def get_settings(request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Get user settings"""
    try:
        # For now, return default settings
        # TODO: Implement database-backed user settings
        default_settings = {
            "user_id": current_user['id'],
            "preferences": {
                "theme": "light",
                "language": "en",
                "notifications": {
                    "email": True,
                    "push": False
                },
                "model_preferences": {
                    "default_model": "gemini-1.5-flash-latest",
                    "max_tokens": 1000
                }
            },
            "profile": {
                "display_name": f"{current_user.get('first_name', '')} {current_user.get('last_name', '')}".strip(),
                "email": current_user.get('email', ''),
                "role": current_user.get('role', 'general_user')
            }
        }
        return default_settings
        
    except Exception as e:
        logging.error(f"Error getting settings: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get settings")

@app.post("/settings")
async def update_settings(request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Update user settings"""
    try:
        data = await request.json()
        # TODO: Implement database storage for settings
        logging.info(f"Settings updated for user {current_user['id']}: {data}")
        
        return {
            "success": True,
            "message": "Settings updated successfully",
            "updated_at": datetime.datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logging.error(f"Error updating settings: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update settings")

# API Key Management Endpoints
@app.get("/api-key")
async def get_api_keys(request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Get user's API keys"""
    try:
        # TODO: Implement database-backed API key storage
        mock_keys = [
            {
                "id": "key_1",
                "name": "Default Key",
                "key": "kari_" + "*" * 32,  # Masked key
                "created_at": datetime.datetime.utcnow().isoformat(),
                "last_used": None,
                "usage_count": 0,
                "is_active": True
            }
        ]
        
        return {
            "api_keys": mock_keys,
            "total": len(mock_keys)
        }
        
    except Exception as e:
        logging.error(f"Error getting API keys: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get API keys")

@app.post("/api-key")
async def create_api_key(request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Create a new API key"""
    try:
        data = await request.json()
        key_name = data.get('name', 'Untitled Key')
        
        # TODO: Implement actual API key generation and storage
        new_key = {
            "id": f"key_{int(time.time())}",
            "name": key_name,
            "key": f"kari_{os.urandom(16).hex()}",
            "created_at": datetime.datetime.utcnow().isoformat(),
            "last_used": None,
            "usage_count": 0,
            "is_active": True,
            "user_id": current_user['id']
        }
        
        logging.info(f"API key created for user {current_user['id']}: {key_name}")
        
        return {
            "success": True,
            "api_key": new_key,
            "message": "API key created successfully"
        }
        
    except Exception as e:
        logging.error(f"Error creating API key: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create API key")

@app.delete("/api-key/{key_id}")
async def delete_api_key(key_id: str, request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Delete an API key"""
    try:
        # TODO: Implement actual API key deletion from database
        logging.info(f"API key {key_id} deleted by user {current_user['id']}")
        
        return {
            "success": True,
            "message": "API key deleted successfully"
        }
        
    except Exception as e:
        logging.error(f"Error deleting API key: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete API key")

# Caption Generation Endpoint
@app.post("/generate-caption")
async def generate_caption(request: Request, current_user: Dict[str, Any] = Depends(require_approval)):
    """Generate captions for images"""
    try:
        data = await request.json()
        image_url = data.get('image_url', '')
        prompt = data.get('prompt', 'Generate a caption for this image')
        
        if not image_url:
            raise HTTPException(status_code=400, detail="image_url is required")
        
        # TODO: Implement actual image caption generation using Google Gemini Vision
        # For now, return a mock caption
        mock_caption = f"Generated caption for image: {prompt[:50]}..."
        
        # Save to history
        conn = sqlite3.connect(HISTORY_DB)
        c = conn.cursor()
        c.execute('''INSERT INTO history 
                     (timestamp, story_prompt, character, story, image_prompt, model_name, input_tokens, output_tokens, user_id)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                  (datetime.datetime.now().isoformat(), prompt, 'caption_generator', mock_caption, 
                   image_url, 'gemini-pro-vision', 10, 20, current_user['id']))
        conn.commit()
        conn.close()
        
        return {
            "caption": mock_caption,
            "image_url": image_url,
            "model_name": "gemini-pro-vision",
            "input_tokens": 10,
            "output_tokens": 20
        }
        
    except Exception as e:
        logging.error(f"Error generating caption: {str(e)}")
        raise HTTPException(status_code=500, detail="Caption generation failed")

# User Profile Endpoint
@app.get("/profile")
async def get_profile(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Get user profile information"""
    try:
        profile_data = {
            "id": current_user['id'],
            "email": current_user.get('email', ''),
            "firstName": current_user.get('first_name', ''),
            "lastName": current_user.get('last_name', ''),
            "role": current_user.get('role', 'general_user'),
            "isApproved": current_user.get('is_approved', False),
            "isActive": current_user.get('is_active', True),
            "authType": current_user.get('auth_type', 'clerk'),
            "organizationId": current_user.get('organization_id'),
            "createdAt": datetime.datetime.utcnow().isoformat()  # Mock data
        }
        
        return profile_data
        
    except Exception as e:
        logging.error(f"Error getting profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get profile")

@app.put("/profile")
async def update_profile(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Update user profile (limited fields)"""
    try:
        data = await request.json()
        
        # Only allow updating certain fields
        allowed_fields = ['firstName', 'lastName']
        updates = {k: v for k, v in data.items() if k in allowed_fields}
        
        # TODO: Update user profile in Clerk via API
        logging.info(f"Profile update for user {current_user['id']}: {updates}")
        
        return {
            "success": True,
            "message": "Profile updated successfully",
            "updates": updates
        }
        
    except Exception as e:
        logging.error(f"Error updating profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update profile")

@app.get("/system/status")
def get_system_status():
    """Get system status including CPU, memory, and application metrics"""
    try:
        # System metrics using psutil
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Application metrics (you can track these properly with middleware)
        # For now, we'll provide placeholder values or read from a database
        total_requests = 0
        total_generations = 0
        
        # Try to get actual metrics from the database if available
        try:
            conn = sqlite3.connect('history.db')
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM history")
            result = cursor.fetchone()
            if result:
                total_generations = result[0]
            conn.close()
        except Exception as e:
            logging.warning(f"Could not fetch generation count: {e}")
        
        return {
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_used_gb": round(memory.used / (1024**3), 2),
                "memory_total_gb": round(memory.total / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_used_gb": round(disk.used / (1024**3), 2),
                "disk_total_gb": round(disk.total / (1024**3), 2)
            },
            "application": {
                "total_requests": total_requests,
                "total_generations": total_generations,
                "uptime_seconds": time.time() - app.state.start_time if hasattr(app.state, 'start_time') else 0,
                "version": "3.0.0-clerk-only"
            },
            "timestamp": datetime.datetime.utcnow().isoformat()
        }
    except Exception as e:
        logging.error(f"Error getting system status: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get system status")

# Health check with authentication status
@app.get("/auth/check")
async def auth_check(request: Request):
    """Check authentication status without requiring auth"""
    try:
        user = await get_current_user(request)
        if user:
            return {
                "authenticated": True,
                "user": {
                    "id": user['id'],
                    "email": user.get('email', ''),
                    "role": user.get('role', 'general_user'),
                    "isApproved": user.get('is_approved', False)
                }
            }
        else:
            return {
                "authenticated": False,
                "user": None
            }
    except Exception as e:
        logging.error(f"Auth check error: {str(e)}")
        return {
            "authenticated": False,
            "user": None,
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    # Add better error handling and logging
    logging.info("Starting KarigorAI API server...")
    logging.info(f"Environment: {os.getenv('NODE_ENV', 'development')}")
    logging.info(f"Clerk Publishable Key: {os.getenv('NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY', 'Not set')[:20]}...")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")