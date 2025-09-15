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

# Import authentication components
from auth_models import init_auth_db
from auth_middleware import AuthMiddleware, get_current_user, require_auth, require_permission, get_current_user_required
from auth_routes import auth_router

# Configure multiprocessing to avoid memory leaks
multiprocessing.set_start_method('spawn', force=True)

# Configure logging for iOS deployment monitoring
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('lekhok_api.log')
    ]
)

# Initialize authentication database
init_auth_db()

app = FastAPI(
    title="KarigorAI API",
    description="Enhanced KarigorAI with role-based authentication system",
    version="2.0.0"
)

# Add authentication middleware
app.add_middleware(AuthMiddleware)

# iOS-specific middleware for better mobile support
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest
from starlette.responses import Response

class iOSCompatibilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: StarletteRequest, call_next):
        # Add iOS-specific headers and handling
        response = await call_next(request)
        
        # Add headers for iOS compatibility
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # iOS network timeout handling
        response.headers["Keep-Alive"] = "timeout=30, max=1000"
        
        return response

app.add_middleware(iOSCompatibilityMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:3001", 
        "http://localhost:3002",
        # iOS deployment origins - update these with your actual domain
        "https://your-api-domain.com",
        "https://api.lekhok.com",  # Example production domain
        "*"  # Temporary for iOS testing - restrict in production
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization", 
        "Accept",
        "Origin",
        "X-Requested-With",
        "User-Agent",  # iOS specific
        "X-Session-Token",  # Custom session token header
        "X-Clerk-Token",  # Clerk authentication token
        "X-Clerk-User-Id",  # Clerk user ID
    ],
    expose_headers=["Content-Length", "Content-Type"],
)

# Include authentication routes
app.include_router(auth_router)

# Create admin router for Clerk user management
admin_router = APIRouter(prefix="/admin", tags=["admin"])

# Pydantic models for admin endpoints
class UserActionRequest(BaseModel):
    user_id: str
    action: str  # approve, reject, suspend, activate
    reason: Optional[str] = None
    approved_by: Optional[str] = None

class ClerkUserResponse(BaseModel):
    id: str
    email: str
    firstName: str
    lastName: str
    fullName: str
    imageUrl: str
    createdAt: int
    lastSignInAt: Optional[int]
    emailVerified: bool
    publicMetadata: Dict[str, Any]

class UsersListResponse(BaseModel):
    data: List[ClerkUserResponse]
    totalCount: int

# Clerk user management endpoints
@admin_router.get("/clerk-users", response_model=UsersListResponse)
async def get_clerk_users(
    request: Request,
    limit: int = 20,
    offset: int = 0,
    query: Optional[str] = None,
    role: Optional[str] = None,
    approval_status: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get paginated list of Clerk users with filtering"""
    try:
        # Check admin permissions
        if current_user.get('role') not in ['super_admin', 'organization_user']:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Mock response for now - in production this would call Clerk's API
        # This endpoint would need to:
        # 1. Validate the admin user's permissions via Clerk
        # 2. Query Clerk's Users API with filters
        # 3. Return paginated results
        
        mock_users = [
            {
                "id": "user_123",
                "email": "test@example.com",
                "firstName": "John",
                "lastName": "Doe",
                "fullName": "John Doe",
                "imageUrl": "https://example.com/avatar.jpg",
                "createdAt": int(time.time() * 1000) - 86400000,  # 1 day ago
                "lastSignInAt": int(time.time() * 1000) - 3600000,  # 1 hour ago
                "emailVerified": True,
                "publicMetadata": {
                    "role": "general_user",
                    "is_approved": False,
                    "status": "pending"
                }
            },
            {
                "id": "user_456", 
                "email": "admin@example.com",
                "firstName": "Jane",
                "lastName": "Admin",
                "fullName": "Jane Admin",
                "imageUrl": "https://example.com/admin-avatar.jpg",
                "createdAt": int(time.time() * 1000) - 2592000000,  # 30 days ago
                "lastSignInAt": int(time.time() * 1000) - 1800000,  # 30 minutes ago
                "emailVerified": True,
                "publicMetadata": {
                    "role": "organization_user",
                    "is_approved": True,
                    "status": "approved"
                }
            }
        ]
        
        # Apply filters (mock filtering)
        filtered_users = mock_users
        if approval_status:
            filtered_users = [u for u in filtered_users if u["publicMetadata"].get("status") == approval_status]
        if role:
            filtered_users = [u for u in filtered_users if u["publicMetadata"].get("role") == role]
        if query:
            query = query.lower()
            filtered_users = [u for u in filtered_users if 
                            query in u["email"].lower() or 
                            query in u["fullName"].lower()]
        
        # Apply pagination
        total_count = len(filtered_users)
        paginated_users = filtered_users[offset:offset + limit]
        
        return UsersListResponse(
            data=paginated_users,
            totalCount=total_count
        )
        
    except Exception as e:
        logging.error(f"Error fetching Clerk users: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch users")

@admin_router.post("/manage-user")
async def manage_user_action(
    request: Request, 
    action_request: UserActionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Perform admin actions on users (approve, reject, suspend, activate)"""
    try:
        # Check admin permissions
        if current_user.get('role') not in ['super_admin', 'organization_user']:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Validate admin permissions (check if current user is admin)
        # In production, this would validate via Clerk's API
        
        user_id = action_request.user_id
        action = action_request.action
        reason = action_request.reason
        approved_by = action_request.approved_by
        
        # Mock implementation - in production this would:
        # 1. Validate admin user permissions via Clerk
        # 2. Update user metadata via Clerk's API
        # 3. Send notification emails if needed
        # 4. Log the action for audit trail
        
        if action == "approve":
            metadata_update = {
                "is_approved": True,
                "status": "approved",
                "approval_date": datetime.datetime.utcnow().isoformat(),
                "approved_by": approved_by
            }
        elif action == "reject":
            metadata_update = {
                "is_approved": False,
                "status": "rejected",
                "rejection_date": datetime.datetime.utcnow().isoformat(),
                "rejected_by": approved_by,
                "rejection_reason": reason
            }
        elif action == "suspend":
            metadata_update = {
                "status": "suspended",
                "suspension_date": datetime.datetime.utcnow().isoformat(),
                "suspended_by": approved_by,
                "suspension_reason": reason
            }
        elif action == "activate":
            metadata_update = {
                "status": "approved",
                "is_approved": True,
                "activation_date": datetime.datetime.utcnow().isoformat(),
                "activated_by": approved_by
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        logging.info(f"Admin action: {action} user {user_id} by {approved_by}. Metadata: {metadata_update}")
        
        return {
            "success": True,
            "message": f"User {action} successful",
            "user_id": user_id,
            "action": action,
            "metadata_updated": metadata_update
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error managing user {action_request.user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to perform user action")

@admin_router.get("/notification-stats")
async def get_notification_stats(
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get admin notification statistics (pending approvals, recent registrations)"""
    try:
        # Check admin permissions
        if current_user.get('role') not in ['super_admin', 'organization_user']:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Mock implementation - in production this would:
        # 1. Validate admin user permissions via Clerk
        # 2. Query Clerk's Users API for pending approvals
        # 3. Count recent registrations in the last 24 hours
        # 4. Return real-time statistics
        
        current_time = datetime.datetime.utcnow()
        
        # Mock stats based on current time for demo
        mock_stats = {
            "pending_approvals": 3,  # Users with status: pending or is_approved: false
            "recent_registrations": 5,  # Users registered in last 24 hours
            "last_checked": current_time.isoformat(),
            "total_users": 47,
            "approval_rate": 0.85,  # 85% approval rate
            "avg_approval_time_hours": 18.5
        }
        
        logging.info(f"Admin notification stats requested at {current_time}")
        
        return mock_stats
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error fetching notification stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch notification statistics")

# Include admin router
app.include_router(admin_router)

# Handle OPTIONS requests for CORS preflight
@app.options("/{path:path}")
async def handle_options(path: str):
    """Handle all OPTIONS requests for CORS preflight"""
    return {"message": "OK"}

agent = CharacterBasedAgent()

# Global cleanup registry
cleanup_registry = []

def register_cleanup(cleanup_func):
    """Register cleanup function to be called on shutdown"""
    cleanup_registry.append(cleanup_func)

def cleanup_resources():
    """Clean up all registered resources"""
    for cleanup_func in cleanup_registry:
        try:
            cleanup_func()
        except Exception as e:
            logging.error(f"Error during cleanup: {e}")

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    logging.info(f"Received signal {signum}, cleaning up...")
    cleanup_resources()
    os._exit(0)

# Register signal handlers
signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

# Register cleanup on normal exit
atexit.register(cleanup_resources)

# Register metrics thread cleanup
def cleanup_metrics_thread():
    """Cleanup metrics collection thread"""
    try:
        # Note: daemon threads will automatically terminate
        pass
    except Exception as e:
        logging.error(f"Error cleaning up metrics thread: {e}")

def cleanup_agent():
    """Cleanup the main agent and its resources"""
    try:
        if hasattr(agent, 'cleanup'):
            agent.cleanup()
    except Exception as e:
        logging.error(f"Error cleaning up agent: {e}")

register_cleanup(cleanup_metrics_thread)
register_cleanup(cleanup_agent)

# --- SQLite History Setup ---
HISTORY_DB = 'history.db'

# --- Analytics & Monitoring Setup ---
analytics_data = {
    "sessions": [],
    "generations": [],
    "errors": [],
    "performance": []
}

# Historical system metrics for graphs (last 5 minutes)
system_metrics_history = []

# CPU tracking variables
# Removed unused _cpu_percent_cache since we now use direct measurement from metrics history

system_metrics = {
    "start_time": time.time(),
    "total_requests": 0,
    "total_errors": 0,
    "total_generations": 0
}

def collect_system_metrics():
    """Collect and store system metrics for historical tracking"""
    # Use interval-based measurement for background collection - this is accurate
    cpu_percent = psutil.cpu_percent(interval=1.0)  # 1 second measurement for accuracy
    memory = psutil.virtual_memory()
    
    timestamp = datetime.datetime.utcnow()
    
    metric = {
        "timestamp": timestamp.isoformat(),
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent
    }
    
    system_metrics_history.append(metric)
    
    # Keep only last 5 minutes of data (assuming collection every 30 seconds = 10 data points)
    cutoff_time = timestamp - datetime.timedelta(minutes=5)
    system_metrics_history[:] = [
        m for m in system_metrics_history 
        if datetime.datetime.fromisoformat(m["timestamp"]) > cutoff_time
    ]

def get_system_status():
    """Get current system status and metrics"""
    # Get CPU from latest metrics history if available, otherwise use direct measurement
    cpu_percent = 0.0
    
    if system_metrics_history and len(system_metrics_history) > 0:
        latest_metric = system_metrics_history[-1]
        
        metric_time = datetime.datetime.fromisoformat(latest_metric["timestamp"])
        metric_age = (datetime.datetime.utcnow() - metric_time).total_seconds()
        
        # Use historical data if it's less than 90 seconds old
        if metric_age < 90:
            cpu_percent = latest_metric["cpu_percent"]
        else:
            # Fall back to direct measurement if data is stale
            try:
                cpu_percent = psutil.cpu_percent(interval=0.5)
            except Exception as e:
                cpu_percent = 0.0
    else:
        # No history available, use direct measurement
        try:
            cpu_percent = psutil.cpu_percent(interval=0.5)
        except Exception as e:
            cpu_percent = 0.0
    
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    uptime = time.time() - system_metrics["start_time"]
    
    return {
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "memory_available_gb": memory.available / (1024**3),
            "disk_percent": disk.percent,
            "uptime_seconds": uptime
        },
        "application": {
            "total_requests": system_metrics["total_requests"],
            "total_errors": system_metrics["total_errors"],
            "total_generations": system_metrics["total_generations"],
            "error_rate": system_metrics["total_errors"] / max(system_metrics["total_requests"], 1)
        }
    }

def init_history_db():
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            story_prompt TEXT NOT NULL,
            character TEXT,
            story TEXT NOT NULL,
            image_prompt TEXT NOT NULL,
            favourite INTEGER DEFAULT 0,
            model_name TEXT,
            input_tokens INTEGER,
            output_tokens INTEGER
        )
    ''')
    
    # Migration: add columns if they don't exist
    c.execute("PRAGMA table_info(history)")
    columns = [row[1] for row in c.fetchall()]
    
    if 'favourite' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN favourite INTEGER DEFAULT 0")
    if 'model_name' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN model_name TEXT")
    if 'input_tokens' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN input_tokens INTEGER")
    if 'output_tokens' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN output_tokens INTEGER")
        
    conn.commit()
    conn.close()

init_history_db()

def get_character_metadata(character_name):
    meta_path = f"character_configs/{character_name}.meta.json"
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "created_at": None,
        "usage_count": 0,
        "last_used": None
    }

def save_character_metadata(character_name, meta):
    meta_path = f"character_configs/{character_name}.meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f)

def ensure_character_metadata():
    config_dir = "character_configs"
    if not os.path.exists(config_dir):
        print(f"[Migration] Directory '{config_dir}' does not exist. Skipping metadata migration.")
        return
    for file in os.listdir(config_dir):
        if file.endswith('.yaml'):
            character_name = file.replace('_config.yaml', '').replace('__config.yaml', '').replace('.yaml', '')
            meta_path = os.path.join(config_dir, f"{character_name}.meta.json")
            if not os.path.exists(meta_path):
                meta = {
                    "created_at": datetime.datetime.utcnow().isoformat(),
                    "usage_count": 0,
                    "last_used": None
                }
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(meta, f)
                print(f"[Migration] Created metadata for character: {character_name}")

# Ensure all characters have metadata on startup
ensure_character_metadata()

# Manual migration script (run this if needed)
if __name__ == "__main__":
    print("Running manual character metadata migration...")
    ensure_character_metadata()
    print("Migration complete.")

@app.get("/characters")
@require_permission("character_view")
async def get_characters(request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get list of available characters (requires character view permission)"""
    char_names = agent.list_available_characters()
    characters = []
    himu_character = None
    
    for name in char_names:
        meta = get_character_metadata(name)
        character_data = {
            "id": name,
            "name": name,
            **meta
        }
        
        # Separate Himu character to put it first
        if name.lower() == "himu":
            himu_character = character_data
        else:
            characters.append(character_data)
    
    # Put Himu first in the list if it exists
    if himu_character:
        characters.insert(0, himu_character)
    
    return {"characters": characters}

@app.post("/load_character")
@require_permission("character_view")
async def load_character(request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Load a character (requires character view permission)"""
    data = await request.json()
    character = data.get("character")
    success = agent.load_character(character)
    return {"success": success}

@app.post("/generate")
@require_permission("story_generate")
async def generate(request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Generate a story (requires story generation permission)"""
    start_time = time.time()
    try:
        data = await request.json()
        story_prompt = data.get("storyIdea")
        character = data.get("character")
        if character:
            agent.load_character(character)
        story, image_prompt, model_name, input_tokens, output_tokens = agent.generate_story_and_image(story_prompt)
        
        # Update usage metadata
        if character:
            meta = get_character_metadata(character)
            meta["usage_count"] = meta.get("usage_count", 0) + 1
            meta["last_used"] = datetime.datetime.utcnow().isoformat()
            save_character_metadata(character, meta)
            
        # --- Log to history with enhanced tracking including user ---
        conn = sqlite3.connect(HISTORY_DB)
        c = conn.cursor()
        
        # Add user_id column if it doesn't exist
        c.execute("PRAGMA table_info(history)")
        columns = [row[1] for row in c.fetchall()]
        if 'user_id' not in columns:
            c.execute("ALTER TABLE history ADD COLUMN user_id INTEGER")
            conn.commit()
        
        c.execute(
            "INSERT INTO history (timestamp, story_prompt, character, story, image_prompt, model_name, input_tokens, output_tokens, user_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.datetime.utcnow().isoformat(), story_prompt if story_prompt else "", character if character else "", story if story else "", image_prompt if image_prompt else "", model_name if model_name else "", input_tokens if input_tokens else 0, output_tokens if output_tokens else 0, current_user['id'] if current_user else None)
        )
        conn.commit()
        conn.close()
        
        # Track metrics
        system_metrics["total_generations"] += 1
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/generate", True, response_time)
        
        return {"story": story, "imagePrompt": image_prompt, "modelName": model_name, "inputTokens": input_tokens, "outputTokens": output_tokens}
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/generate", False, response_time)
        raise e

@app.get("/history")
@require_permission("story_view_own")
async def get_history(request: Request, sort: str = 'desc', current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get user's story history (requires view own stories permission)"""
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    
    # Add user_id column if it doesn't exist
    c.execute("PRAGMA table_info(history)")
    columns = [row[1] for row in c.fetchall()]
    if 'user_id' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN user_id INTEGER")
        conn.commit()
    
    order_by = "timestamp DESC"
    if sort == 'asc':
        order_by = "timestamp ASC"
    elif sort == 'model':
        order_by = "character ASC, timestamp DESC"
    
    # Filter by user if not super admin
    if current_user and current_user['role'] != 'super_admin':
        c.execute(f"SELECT id, timestamp, story_prompt, character, story, image_prompt, favourite, model_name, input_tokens, output_tokens FROM history WHERE user_id = ? OR user_id IS NULL ORDER BY {order_by}", (current_user['id'],))
    else:
        c.execute(f"SELECT id, timestamp, story_prompt, character, story, image_prompt, favourite, model_name, input_tokens, output_tokens FROM history ORDER BY {order_by}")
    
    rows = c.fetchall()
    conn.close()
    history = [
        {
            "id": row[0],
            "timestamp": row[1],
            "storyPrompt": row[2],
            "character": row[3],
            "story": row[4],
            "imagePrompt": row[5],
            "favourite": bool(row[6]),
            "modelName": row[7],
            "inputTokens": row[8],
            "outputTokens": row[9],
        }
        for row in rows
    ]
    return {"history": history}

@app.post("/history/{history_id}/favourite")
@require_permission("story_edit_own")
async def toggle_favourite(request: Request, history_id: int, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Toggle favourite status of a story (requires edit own stories permission)"""
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    
    # Check ownership or admin privileges
    if current_user['role'] != 'super_admin':
        c.execute("SELECT favourite, user_id FROM history WHERE id = ?", (history_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="History record not found")
        if row[1] != current_user['id'] and row[1] is not None:
            conn.close()
            raise HTTPException(status_code=403, detail="Access denied")
    else:
        c.execute("SELECT favourite FROM history WHERE id = ?", (history_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="History record not found")
    
    new_fav = 0 if row[0] else 1
    c.execute("UPDATE history SET favourite = ? WHERE id = ?", (new_fav, history_id))
    conn.commit()
    conn.close()
    return {"success": True, "favourite": bool(new_fav)}

@app.get("/favourites")
@require_permission("story_view_own")
async def get_favourites(request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get user's favourite stories (requires view own stories permission)"""
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    
    # Filter by user if not super admin
    if current_user['role'] != 'super_admin':
        c.execute("SELECT id, timestamp, story_prompt, character, story, image_prompt, favourite, model_name, input_tokens, output_tokens FROM history WHERE favourite = 1 AND (user_id = ? OR user_id IS NULL) ORDER BY timestamp DESC", (current_user['id'],))
    else:
        c.execute("SELECT id, timestamp, story_prompt, character, story, image_prompt, favourite, model_name, input_tokens, output_tokens FROM history WHERE favourite = 1 ORDER BY timestamp DESC")
    
    rows = c.fetchall()
    conn.close()
    favourites = [
        {
            "id": row[0],
            "timestamp": row[1],
            "storyPrompt": row[2],
            "character": row[3],
            "story": row[4],
            "imagePrompt": row[5],
            "favourite": bool(row[6]),
            "modelName": row[7],
            "inputTokens": row[8],
            "outputTokens": row[9],
        }
        for row in rows
    ]
    return {"favourites": favourites}

@app.delete("/history/{history_id}")
@require_permission("story_delete_own")
async def delete_history_record(request: Request, history_id: int, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Delete a story from history (requires delete own stories permission)"""
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    
    # Check ownership or admin privileges
    if current_user['role'] != 'super_admin':
        c.execute("SELECT user_id FROM history WHERE id = ?", (history_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="History record not found")
        if row[0] != current_user['id'] and row[0] is not None:
            conn.close()
            raise HTTPException(status_code=403, detail="Access denied")
    else:
        # Check if record exists for admin
        c.execute("SELECT id FROM history WHERE id = ?", (history_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="History record not found")
    
    # Delete the record
    c.execute("DELETE FROM history WHERE id = ?", (history_id,))
    conn.commit()
    conn.close()
    return {"success": True, "message": "History record deleted successfully"}

# --- Character Management Endpoints ---
@app.post("/characters")
@require_permission("character_create")
async def add_character(
    request: Request,
    character: str = Form(...),
    name: str = Form(...),
    config: str = Form(...),
    persona_file: UploadFile = File(...),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Add a new character (requires character creation permission)"""
    if not character or not name or not config or not persona_file:
        raise HTTPException(status_code=400, detail="Character ID, name, config, and persona file are required")
    
    # Check character creation limits for organization users
    from auth_models import AuthService
    user_id = current_user['id']
    user_role = current_user.get('role', 'general_user')
    
    if user_role == 'organization_user':
        can_create, message = AuthService.can_create_character(user_id)
        if not can_create:
            raise HTTPException(status_code=403, detail=message)

    # Create character_configs directory if it doesn't exist
    os.makedirs("character_configs", exist_ok=True)
    os.makedirs("personas", exist_ok=True)

    # Always save persona file as personas/{character}.txt
    persona_path = f"personas/{character}.txt"
    try:
        contents = await persona_file.read()
        with open(persona_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save persona file: {str(e)}")

    # Parse and validate YAML, always inject correct persona_file
    try:
        yaml_config = yaml.safe_load(config)
        if not isinstance(yaml_config, dict):
            raise ValueError("Config must be a YAML object")
        yaml_config["persona_file"] = f"{character}.txt"
        config = yaml.dump(yaml_config)
    except Exception as e:
        # Clean up persona file if YAML is invalid
        if os.path.exists(persona_path):
            os.remove(persona_path)
        raise HTTPException(status_code=400, detail=f"Invalid YAML config: {str(e)}")

    # Save character config
    config_path = f"character_configs/{character}.yaml"
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(config)
    except Exception as e:
        # Clean up persona file if config save fails
        if os.path.exists(persona_path):
            os.remove(persona_path)
        raise HTTPException(status_code=500, detail=f"Failed to save character config: {str(e)}")

    # Create metadata with creator info
    meta = {
        "created_at": datetime.datetime.utcnow().isoformat(),
        "created_by": current_user['id'],
        "usage_count": 0,
        "last_used": None
    }
    save_character_metadata(character, meta)
    
    # Track character creation for usage limits
    if user_role == 'organization_user':
        AuthService.track_character_creation(user_id, name, character)
    
    return {"success": True}

@app.put("/characters/{character_id}")
async def edit_character(character_id: str, request: Request):
    data = await request.json()
    config = data.get("config")
    if not config:
        raise HTTPException(status_code=400, detail="Config required")
    config_path = f"character_configs/{character_id}.yaml"
    with open(config_path, "w", encoding="utf-8") as f:
        f.write(config)
    return {"success": True}

@app.delete("/characters/{character_id}")
@require_permission("character_delete")
async def delete_character(
    character_id: str, 
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    config_path = f"character_configs/{character_id}.yaml"
    persona_path = f"personas/{character_id}.txt"
    meta_path = f"character_configs/{character_id}.meta.json"
    
    # Delete all associated files
    for path in [config_path, persona_path, meta_path]:
        if os.path.exists(path):
            os.remove(path)
    
    # Track character deletion for usage limits
    from auth_models import AuthService
    AuthService.track_character_deletion(character_id)
    
    return {"success": True}

# --- Organization Character Limit Management ---
@app.get("/organizations/{organization_id}/character-stats")
@require_permission("system_admin")
async def get_organization_character_stats(
    organization_id: int,
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get character usage statistics for an organization (super admin only)"""
    from auth_models import AuthService
    stats = AuthService.get_organization_character_stats(organization_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Organization not found")
    return stats

@app.post("/organizations/{organization_id}/character-limit")
@require_permission("system_admin")
async def set_organization_character_limit(
    organization_id: int,
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Set character creation limit for an organization (super admin only)"""
    data = await request.json()
    limit = data.get("limit")
    
    if not isinstance(limit, int) or limit < 0:
        raise HTTPException(status_code=400, detail="Limit must be a non-negative integer")
    
    from auth_models import AuthService
    success = AuthService.set_organization_character_limit(organization_id, limit)
    
    if not success:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    return {"success": True, "message": f"Character limit set to {limit}"}

@app.get("/user/character-limits")
async def get_user_character_limits(
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get character creation limits and usage for the current user"""
    from auth_models import AuthService
    user_id = current_user['id']
    user_role = current_user.get('role', 'general_user')
    
    if user_role == 'super_admin':
        return {
            "role": user_role,
            "unlimited": True,
            "message": "Super admin has unlimited character creation"
        }
    elif user_role == 'general_user':
        return {
            "role": user_role,
            "can_create": False,
            "message": "General users cannot create characters"
        }
    elif user_role == 'organization_user':
        can_create, message = AuthService.can_create_character(user_id)
        
        # Get detailed stats if user belongs to an organization
        organization_id = current_user.get('organization_id')
        if organization_id:
            limit = AuthService.get_organization_character_limit(organization_id)
            usage = AuthService.get_organization_character_usage(organization_id)
            return {
                "role": user_role,
                "can_create": can_create,
                "message": message,
                "organization_id": organization_id,
                "limit": limit,
                "usage": usage,
                "remaining": limit - usage
            }
        else:
            return {
                "role": user_role,
                "can_create": False,
                "message": "Organization user must belong to an organization"
            }
    
    return {
        "role": user_role,
        "can_create": False,
        "message": "Unknown user role"
    }

# --- AI Settings Endpoints ---
@app.get("/settings")
def get_settings():
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        return {"settings": f.read()}

@app.post("/settings")
async def update_settings(request: Request):
    start_time = time.time()
    try:
        data = await request.json()
        settings = data.get("settings")
        if not settings:
            raise HTTPException(status_code=400, detail="Settings required")
        
        # Validate YAML
        try:
            yaml.safe_load(settings)
        except yaml.YAMLError as e:
            raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")
        
        with open("agent_config.yaml", "w", encoding="utf-8") as f:
            f.write(settings)
        
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/settings", True, response_time)
        return {"success": True}
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/settings", False, response_time)
        raise e

@app.get("/settings/safety")
def get_safety_settings():
    """Get safety and content control settings"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"safety": config.get("safety", {})}

@app.post("/settings/safety")
async def update_safety_settings(request: Request):
    """Update safety and content control settings"""
    data = await request.json()
    safety_settings = data.get("safety")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["safety"] = safety_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/performance")
def get_performance_settings():
    """Get performance and reliability settings"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"performance": config.get("performance", {})}

@app.post("/settings/performance")
async def update_performance_settings(request: Request):
    """Update performance and reliability settings"""
    data = await request.json()
    performance_settings = data.get("performance")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["performance"] = performance_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/story-generation")
def get_story_generation_settings():
    """Get story generation preferences"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"story_generation": config.get("story_generation", {})}

@app.post("/settings/story-generation")
async def update_story_generation_settings(request: Request):
    """Update story generation preferences"""
    data = await request.json()
    story_settings = data.get("story_generation")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["story_generation"] = story_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/image-generation")
def get_image_generation_settings():
    """Get image generation controls"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"image_generation": config.get("image_generation", {})}

@app.post("/settings/image-generation")
async def update_image_generation_settings(request: Request):
    """Update image generation controls"""
    data = await request.json()
    image_settings = data.get("image_generation")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["image_generation"] = image_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/system")
def get_system_settings():
    """Get system and monitoring settings"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"system": config.get("system", {})}

@app.post("/settings/system")
async def update_system_settings(request: Request):
    """Update system and monitoring settings"""
    data = await request.json()
    system_settings = data.get("system")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["system"] = system_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/analytics")
def get_analytics_settings():
    """Get analytics dashboard settings"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"analytics": config.get("analytics", {})}

@app.post("/settings/analytics")
async def update_analytics_settings(request: Request):
    """Update analytics dashboard settings"""
    data = await request.json()
    analytics_settings = data.get("analytics")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["analytics"] = analytics_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/developer")
def get_developer_settings():
    """Get developer options"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"developer": config.get("developer", {})}

@app.post("/settings/developer")
async def update_developer_settings(request: Request):
    """Update developer options"""
    data = await request.json()
    developer_settings = data.get("developer")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["developer"] = developer_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

@app.get("/settings/ai")
def get_ai_settings():
    """Get AI settings including image and text generation configuration"""
    try:
        with open('agent_config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        ai_settings = config.get('ai_settings', {})
        return {"ai_settings": ai_settings}
    except Exception as e:
        logging.error(f"Error loading AI settings: {str(e)}")
        return {"ai_settings": {}}

@app.post("/settings/ai")
async def update_ai_settings(request: Request):
    """Update AI settings configuration"""
    try:
        data = await request.json()
        ai_settings = data.get('ai_settings', {})
        
        # Load current config
        with open('agent_config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Update AI settings
        config['ai_settings'] = ai_settings
        
        # Save updated config
        with open('agent_config.yaml', 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
        
        logging.info("AI settings updated successfully")
        return {"success": True, "message": "AI settings updated successfully"}
        
    except Exception as e:
        logging.error(f"Error updating AI settings: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update AI settings")

# --- Analytics & Monitoring Endpoints ---
@app.get("/analytics/dashboard")
def get_analytics_dashboard():
    """Get comprehensive analytics dashboard data"""
    
    # Get system status
    status = get_system_status()
    
    # Get recent activity from history
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    
    # Last 24 hours activity
    yesterday = (datetime.datetime.utcnow() - datetime.timedelta(days=1)).isoformat()
    c.execute("SELECT COUNT(*) FROM history WHERE timestamp > ?", (yesterday,))
    recent_generations = c.fetchone()[0]
    
    # Character usage stats
    c.execute("""
        SELECT character, 
               COUNT(*) as usage_count,
               SUM(COALESCE(input_tokens, 0)) as total_input_tokens,
               SUM(COALESCE(output_tokens, 0)) as total_output_tokens
        FROM history 
        WHERE character IS NOT NULL 
        GROUP BY character 
        ORDER BY usage_count DESC 
        LIMIT 10
    """)
    character_usage = [
        {
            "character": row[0], 
            "count": row[1],
            "total_input_tokens": row[2],
            "total_output_tokens": row[3]
        } 
        for row in c.fetchall()
    ]
    
    # Model usage stats
    c.execute("""
        SELECT model_name, COUNT(*) as usage_count, 
               AVG(input_tokens) as avg_input_tokens,
               AVG(output_tokens) as avg_output_tokens
        FROM history 
        WHERE model_name IS NOT NULL 
        GROUP BY model_name 
        ORDER BY usage_count DESC
    """)
    model_usage = [
        {
            "model": row[0], 
            "count": row[1],
            "avg_input_tokens": round(row[2] or 0, 2),
            "avg_output_tokens": round(row[3] or 0, 2)
        } 
        for row in c.fetchall()
    ]
    
    # Daily generation counts for the last week
    c.execute("""
        SELECT DATE(timestamp) as date, COUNT(*) as count
        FROM history 
        WHERE timestamp > datetime('now', '-7 days')
        GROUP BY DATE(timestamp)
        ORDER BY date DESC
    """)
    daily_counts = [{"date": row[0], "count": row[1]} for row in c.fetchall()]
    
    conn.close()
    
    return {
        "system_status": status,
        "recent_activity": {
            "generations_24h": recent_generations,
            "daily_counts": daily_counts
        },
        "usage_statistics": {
            "character_usage": character_usage,
            "model_usage": model_usage
        },
        "performance_metrics": analytics_data["performance"][-50:],  # Last 50 metrics
        "system_metrics_history": system_metrics_history  # Add historical metrics for graphs
    }

@app.get("/analytics/export")
def export_analytics_data(format: str = "json"):
    """Export analytics data in various formats"""
    
    # Get all history data
    conn = sqlite3.connect(HISTORY_DB)
    c = conn.cursor()
    c.execute("SELECT * FROM history ORDER BY timestamp DESC")
    rows = c.fetchall()
    columns = [description[0] for description in c.description]
    conn.close()
    
    data = [dict(zip(columns, row)) for row in rows]
    
    if format == "json":
        return {"data": data, "export_time": datetime.datetime.utcnow().isoformat()}
    else:
        raise HTTPException(status_code=400, detail="Only JSON format is currently supported")

@app.get("/system/status")
def get_system_status_endpoint():
    """Get real-time system status"""
    return get_system_status()

@app.get("/system/health")
def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

# --- Gemini API Key Endpoints ---
@app.get("/api-key")
def get_api_key():
    load_dotenv()
    api_key = os.getenv("GOOGLE_GEMINI_API_KEY", "")
    masked = (api_key[:2] + "****" + api_key[-2:]) if api_key else None
    return {"set": bool(api_key), "masked": masked}

@app.post("/api-key")
async def set_api_key(request: Request):
    data = await request.json()
    api_key = data.get("api_key")
    if not api_key or not isinstance(api_key, str):
        raise HTTPException(status_code=400, detail="API key required")
    
    # Update .env file
    set_key(".env", "GOOGLE_GEMINI_API_KEY", api_key)
    
    # Reinitialize the LLM handler with the new API key
    try:
        success = agent.reinitialize_llm_handler()
        if success:
            return {"success": True, "message": "API key updated and LLM handler reinitialized successfully"}
        else:
            return {"success": False, "error": "Failed to reinitialize LLM handler with new API key"}
    except Exception as e:
        return {"success": False, "error": f"Error updating LLM handler: {str(e)}"}

@app.post("/generate-image")
async def generate_image(request: Request):
    """Generate image from image prompt using configured AI model"""
    start_time = time.time()
    try:
        data = await request.json()
        image_prompt = data.get("imagePrompt", "")
        
        if not image_prompt:
            raise HTTPException(status_code=400, detail="Image prompt is required")
        
        # Load AI settings from config
        with open('agent_config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        ai_settings = config.get('ai_settings', {}).get('image_generation', {})
        quality = ai_settings.get('quality', 'high')
        style = ai_settings.get('style', 'realistic')
        size = ai_settings.get('size', '1024x1024')
        enhance_prompt = ai_settings.get('enhance_prompt', True)
        
        # Enhance prompt if enabled
        if enhance_prompt:
            enhanced_prompt = f"Create a {quality} quality, {style} style image: {image_prompt}. Make it visually appealing and detailed."
        else:
            enhanced_prompt = image_prompt
        
        # Call the image generation function from LLM handler directly
        try:
            # Use the LLM handler's generate_image method which returns ImageGenerationResult
            result = agent.llm_handler.generate_image(enhanced_prompt, quality=quality, size=size)
            
            # Log successful generation
            response_time = (time.time() - start_time) * 1000
            log_request_metric("/generate-image", True, response_time)
            
            return {
                "success": True,
                "image_data": result.image_data,
                "model_used": result.model_name,  # Use actual model name from result
                "prompt_used": result.prompt_used,
                "settings": {
                    "quality": quality,
                    "style": style,
                    "size": size
                },
                "generation_time_ms": result.generation_time_ms
            }
            
        except Exception as e:
            logging.error(f"Image generation failed: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")
            
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/generate-image", False, response_time)
        logging.error(f"Error in generate_image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-caption")
@require_permission("story_generate")
async def generate_caption(
    request: Request,
    image: UploadFile = File(...),
    character_id: str = Form(...),
    output_format: str = Form(...),
    tone: str = Form("neutral"),
    length: int = Form(100),
    temperature: Optional[float] = Form(None),
    top_p: Optional[float] = Form(None),
    top_k: Optional[int] = Form(None),
    example_text: Optional[UploadFile] = File(None),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Generate caption from uploaded image using selected character"""
    start_time = time.time()
    
    try:
        # Load caption generation configuration
        with open('agent_config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        caption_config = config.get('caption_generation', {})
        
        # Validate image file
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Invalid image file type")
        
        # Check file size
        max_size_mb = caption_config.get('max_image_size_mb', 5)
        image_data = await image.read()
        if len(image_data) > max_size_mb * 1024 * 1024:
            raise HTTPException(status_code=400, detail=f"Image file too large. Maximum size: {max_size_mb}MB")
        
        # Validate image format
        supported_formats = caption_config.get('supported_image_formats', ['jpeg', 'png', 'webp'])
        file_extension = image.filename.split('.')[-1].lower() if image.filename else ''
        if file_extension not in supported_formats:
            raise HTTPException(status_code=400, detail=f"Unsupported image format. Supported: {', '.join(supported_formats)}")
        
        # Validate output format
        valid_formats = caption_config.get('default_output_formats', [
            "Short Caption", "Descriptive Paragraph", "Short Story", 
            "Poem", "Marketing Snippet", "Product Description"
        ])
        if output_format not in valid_formats:
            raise HTTPException(status_code=400, detail=f"Invalid output format. Valid formats: {', '.join(valid_formats)}")
        
        # Validate tone
        valid_tones = caption_config.get('default_tones', [
            "Neutral", "Humorous", "Formal", "Mysterious", "Optimistic", "Casual"
        ])
        if tone not in valid_tones:
            raise HTTPException(status_code=400, detail=f"Invalid tone. Valid tones: {', '.join(valid_tones)}")
        
        # Process example text if provided
        example_text_content = None
        if example_text:
            if not example_text.content_type or not example_text.content_type.startswith('text/'):
                raise HTTPException(status_code=400, detail="Example file must be a text file")
            
            example_data = await example_text.read()
            max_example_size_kb = caption_config.get('max_example_file_size_kb', 10)
            if len(example_data) > max_example_size_kb * 1024:
                raise HTTPException(status_code=400, detail=f"Example file too large. Maximum size: {max_example_size_kb}KB")
            
            try:
                example_text_content = example_data.decode('utf-8')
            except UnicodeDecodeError:
                raise HTTPException(status_code=400, detail="Example file must be valid UTF-8 text")
        
        # Load character
        if not agent.load_character(character_id):
            raise HTTPException(status_code=400, detail=f"Failed to load character: {character_id}")
        
        # Generate caption
        try:
            caption, model_name, input_tokens, output_tokens, generation_time_ms = agent.generate_caption_from_image(
                image_data=image_data,
                output_format=output_format,
                tone=tone,
                length=length,
                example_text=example_text_content,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k
            )
            
            # Save to history if caption generation was successful
            if not caption.startswith("Error:"):
                try:
                    conn = sqlite3.connect(HISTORY_DB)
                    c = conn.cursor()
                    c.execute("""
                        INSERT INTO history (
                            user_id, character_name, story_prompt, generated_story, 
                            image_prompt, model_name, input_tokens, output_tokens, 
                            generation_time_ms, timestamp, is_favourite
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        current_user.get('id'),
                        character_id,
                        f"Caption Generation - {output_format}",  # Use format as prompt
                        caption,  # Store caption as story
                        f"Image caption in {tone} tone",  # Simple image prompt description
                        model_name,
                        input_tokens,
                        output_tokens,
                        generation_time_ms,
                        datetime.datetime.utcnow().isoformat(),
                        False
                    ))
                    conn.commit()
                    conn.close()
                except Exception as e:
                    logging.warning(f"Failed to save caption to history: {e}")
            
            # Log successful generation
            response_time = (time.time() - start_time) * 1000
            log_request_metric("/generate-caption", True, response_time)
            
            return {
                "success": True,
                "caption": caption,
                "metadata": {
                    "character": character_id,
                    "output_format": output_format,
                    "tone": tone,
                    "length": length,
                    "model_used": model_name,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "generation_time_ms": generation_time_ms,
                    "has_example": example_text_content is not None
                }
            }
            
        except Exception as e:
            logging.error(f"Caption generation failed: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Caption generation failed: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/generate-caption", False, response_time)
        logging.error(f"Error in generate_caption: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Caption generation settings endpoints
@app.get("/settings/caption-generation")
def get_caption_generation_settings():
    """Get caption generation settings"""
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {"caption_generation": config.get("caption_generation", {})}

@app.post("/settings/caption-generation")
async def update_caption_generation_settings(request: Request):
    """Update caption generation settings"""
    data = await request.json()
    caption_settings = data.get("caption_generation")
    
    with open("agent_config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    config["caption_generation"] = caption_settings
    
    with open("agent_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    return {"success": True}

def periodic_metrics_collection():
    """Background thread function to collect metrics every 30 seconds"""
    while True:
        try:
            collect_system_metrics()
            time.sleep(30)  # Collect every 30 seconds
        except Exception as e:
            logging.error(f"Error in periodic metrics collection: {e}")
            time.sleep(30)

def log_request_metric(endpoint: str, success: bool = True, response_time_ms: float = 0):
    """Log request metrics for analytics"""
    system_metrics["total_requests"] += 1
    if not success:
        system_metrics["total_errors"] += 1
    
    metric = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "endpoint": endpoint,
        "success": success,
        "response_time_ms": response_time_ms
    }
    analytics_data["performance"].append(metric)
    
    # Keep only last 1000 metrics
    if len(analytics_data["performance"]) > 1000:
        analytics_data["performance"] = analytics_data["performance"][-1000:]

# Start background metrics collection
metrics_thread = threading.Thread(target=periodic_metrics_collection, daemon=True)
metrics_thread.start()

# --- iOS Deployment API v1 Endpoints ---

# Create API v1 router
api_v1_router = APIRouter(prefix="/api/v1", tags=["iOS API"])

# Request/Response models for iOS API
class GenerateRequest(BaseModel):
    storyIdea: str = Field(..., min_length=1, max_length=1000, description="The story idea to generate content for")
    character: Optional[str] = Field(None, description="Character to use for generation (optional, defaults to MVP character)")

class GenerateResponse(BaseModel):
    story: str = Field(..., description="Generated story content")
    imagePrompt: str = Field(..., description="Generated image prompt/caption")
    modelName: Optional[str] = Field(None, description="AI model used for generation")
    inputTokens: Optional[int] = Field(None, description="Number of input tokens used")
    outputTokens: Optional[int] = Field(None, description="Number of output tokens generated")

class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Error message explaining what went wrong")

@api_v1_router.post("/generate", 
                    response_model=GenerateResponse,
                    responses={
                        400: {"model": ErrorResponse, "description": "Invalid request"},
                        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
                        500: {"model": ErrorResponse, "description": "Internal server error"},
                        503: {"model": ErrorResponse, "description": "Service temporarily unavailable"}
                    },
                    summary="Generate Story and Image Prompt",
                    description="Generate story content and image prompts for iOS app")
async def generate_v1(request: GenerateRequest):
    """
    Generate story and image prompt for iOS deployment
    
    - **storyIdea**: The story concept you want to generate content for
    - **character**: Optional character to personalize the story (defaults to MVP character)
    
    Returns generated story and image prompt within 30 seconds.
    """
    start_time = time.time()
    
    try:
        # Input validation
        if not request.storyIdea or len(request.storyIdea.strip()) == 0:
            raise HTTPException(status_code=400, detail="storyIdea cannot be empty")
        
        if len(request.storyIdea) > 1000:
            raise HTTPException(status_code=400, detail="storyIdea too long (maximum 1000 characters)")
        
        # Default character for MVP if not specified
        character = request.character if request.character else "default_character_for_mvp"
        
        # Always load a character - either specified or default
        if request.character:
            success = agent.load_character(request.character)
            if not success:
                # Fall back to default instead of failing
                character = "default_character_for_mvp"
                logging.warning(f"Failed to load character '{request.character}', using default")
                agent.load_character(character)
        else:
            # Load default character
            success = agent.load_character(character)
            if not success:
                logging.error(f"Failed to load default character '{character}'")
                raise HTTPException(status_code=503, detail="Service configuration error: default character not available")
        
        # Set timeout for generation (25 seconds to allow for response processing)
        def generate_content():
            return agent.generate_story_and_image(request.storyIdea)
        
        try:
            # Run the synchronous function in a thread pool with timeout
            story, image_prompt, model_name, input_tokens, output_tokens = await asyncio.wait_for(
                asyncio.to_thread(generate_content), 
                timeout=25.0
            )
        except asyncio.TimeoutError:
            raise HTTPException(status_code=503, detail="Content generation timed out. Please try again.")
        except Exception as e:
            logging.error(f"Content generation error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")
        
        # Validate generated content
        if not story or len(story.strip()) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate story content")
        
        if not image_prompt or len(image_prompt.strip()) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate image prompt")
        
        # Update usage metadata for character tracking
        if request.character:
            try:
                meta = get_character_metadata(request.character)
                meta["usage_count"] = meta.get("usage_count", 0) + 1
                meta["last_used"] = datetime.datetime.utcnow().isoformat()
                save_character_metadata(request.character, meta)
            except Exception as e:
                # Don't fail the request if metadata update fails
                logging.warning(f"Failed to update character metadata: {e}")
        
        # Log to history (without user authentication for iOS)
        try:
            conn = sqlite3.connect(HISTORY_DB)
            c = conn.cursor()
            c.execute(
                "INSERT INTO history (timestamp, story_prompt, character, story, image_prompt, model_name, input_tokens, output_tokens) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (datetime.datetime.utcnow().isoformat(), request.storyIdea, character, story, image_prompt, model_name or "", input_tokens or 0, output_tokens or 0)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            # Don't fail the request if history logging fails
            logging.warning(f"Failed to log to history: {e}")
        
        # Track metrics
        system_metrics["total_generations"] += 1
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/api/v1/generate", True, response_time)
        
        # Log successful generation for monitoring
        logging.info(f"iOS API: Generated content in {response_time:.2f}ms for story: {request.storyIdea[:50]}...")
        
        return GenerateResponse(
            story=story,
            imagePrompt=image_prompt,
            modelName=model_name,
            inputTokens=input_tokens,
            outputTokens=output_tokens
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/api/v1/generate", False, response_time)
        raise
    except Exception as e:
        # Handle unexpected errors
        response_time = (time.time() - start_time) * 1000
        log_request_metric("/api/v1/generate", False, response_time)
        logging.error(f"iOS API: Unexpected error in generate_v1: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred during content generation")

@api_v1_router.get("/health", 
                   summary="Health Check",
                   description="Check if the API is healthy and ready to serve requests")
async def health_check_v1():
    """Health check endpoint for iOS app monitoring"""
    try:
        # Quick system health checks
        start_time = time.time()
        
        # Test database connectivity
        conn = sqlite3.connect(HISTORY_DB)
        conn.close()
        
        # Test agent availability
        if not hasattr(agent, 'generate_story_and_image'):
            raise Exception("Agent not properly initialized")
        
        response_time = (time.time() - start_time) * 1000
        
        return {
            "status": "healthy",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "response_time_ms": response_time,
            "version": "2.0.0"
        }
    except Exception as e:
        logging.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

@api_v1_router.get("/status",
                   summary="Service Status",
                   description="Get detailed service status and metrics")
async def status_v1():
    """Detailed status endpoint for monitoring"""
    try:
        status = get_system_status()
        return {
            "status": "operational",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "metrics": status,
            "version": "2.0.0"
        }
    except Exception as e:
        logging.error(f"Status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get system status")

# Include the v1 API router
app.include_router(api_v1_router)

# Global exception handler for iOS API consistency
@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    """Handle internal server errors with consistent JSON response"""
    logging.error(f"Internal server error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"}
    )

@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Handle 404 errors with consistent JSON response"""
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors with consistent JSON response"""
    logging.warning(f"Validation error: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    ) 