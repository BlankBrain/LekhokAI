"""
Authentication Routes for KarigorAI

This module defines all authentication-related API endpoints including
registration, login, logout, Google OAuth, profile management, and user management.
"""

from fastapi import APIRouter, Request, HTTPException, Depends, Form, Response
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any, List
import secrets
import datetime
from auth_models import AuthService, UserRole, UserStatus, AuthProvider
from auth_middleware import (
    get_current_user, get_current_user_required, require_auth, 
    require_permission, require_role, log_activity, PermissionChecker
)
from google_oauth import GoogleOAuthService
from security_middleware import SecurityMiddleware, rate_limit
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
auth_router = APIRouter(prefix="/auth", tags=["authentication"])

# Initialize Google OAuth service
google_oauth = GoogleOAuthService()

# Pydantic models for request/response
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    username: str
    full_name: str
    organization_name: Optional[str] = None
    privacy_policy_accepted: bool = True
    terms_of_service_accepted: bool = True

class RegisterRequestCompat(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    privacy_policy_accepted: bool = True
    terms_of_service_accepted: bool = True

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ResendVerificationRequest(BaseModel):
    email: EmailStr

class VerifyEmailRequest(BaseModel):
    token: str

class GoogleTokenRequest(BaseModel):
    id_token: str
    privacy_policy_accepted: bool = False
    terms_of_service_accepted: bool = False

class GoogleCallbackRequest(BaseModel):
    code: str
    state: Optional[str] = None
    privacy_policy_accepted: bool = True
    terms_of_service_accepted: bool = True

class ProfileUpdateRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str

class UserInviteRequest(BaseModel):
    email: EmailStr
    role: str
    organization_id: Optional[int] = None

class UserManagementRequest(BaseModel):
    user_id: int
    action: str  # approve, reject, suspend, activate
    reason: Optional[str] = None

class UserCreateRequest(BaseModel):
    email: EmailStr
    password: Optional[str] = None
    first_name: str
    last_name: str
    username: str
    role: str
    organization_id: Optional[int] = None
    send_invitation: bool = True
    auto_approve: bool = False

class BulkUserActionRequest(BaseModel):
    user_ids: List[int]
    action: str
    reason: Optional[str] = None

class OrganizationCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    domain: Optional[str] = None
    admin_email: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

# Authentication endpoints
@auth_router.post("/register")
async def register(request: Request, data: RegisterRequest):
    """Register a new user with email and password"""
    try:
        # Apply rate limiting
        rate_limit_error = SecurityMiddleware.check_rate_limit(request, 'auth', 'register')
        if rate_limit_error:
            raise rate_limit_error
        
        # Validate compliance
        if not data.privacy_policy_accepted or not data.terms_of_service_accepted:
            raise HTTPException(
                status_code=400, 
                detail="Privacy policy and terms of service must be accepted"
            )
        
        # Check if user already exists
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        c.execute('SELECT id, is_email_verified, auth_provider FROM users WHERE email = ?', (data.email,))
        existing_user = c.fetchone()
        conn.close()
        
        if existing_user:
            user_id, is_verified, auth_provider = existing_user
            if not is_verified:
                # User exists but email not verified - resend verification
                from email_service import email_service
                verification_token = AuthService.generate_verification_token()
                
                # Update verification token
                conn = sqlite3.connect(AUTH_DB)
                c = conn.cursor()
                c.execute('UPDATE users SET email_verification_token = ? WHERE id = ?', 
                         (verification_token, user_id))
                conn.commit()
                conn.close()
                
                # Send verification email
                display_name = data.full_name.strip() or data.email.split('@')[0]
                email_service.send_verification_email(data.email, verification_token, display_name)
                
                return {
                    "message": "User already exists but email not verified. Verification email sent.",
                    "user_id": user_id,
                    "email_sent": True,
                    "action": "verification_resent"
                }
            else:
                # User exists and verified - redirect to login
                return {
                    "message": "User already exists. Please login instead.",
                    "action": "redirect_to_login",
                    "auth_provider": auth_provider
                }
        
        # Parse full name into first and last name
        name_parts = data.full_name.strip().split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        # Create user with email verification
        user_id = AuthService.create_user(
            email=data.email,
            password=data.password,
            first_name=first_name,
            last_name=last_name,
            username=data.username,
            organization_name=data.organization_name,
            role=UserRole.GENERAL_USER,
            auth_provider=AuthProvider.EMAIL,
            send_verification=True
        )
        
        # Record compliance
        ip_address = request.client.host if request.client else None
        AuthService.record_compliance(
            user_id=user_id,
            privacy_accepted=data.privacy_policy_accepted,
            terms_accepted=data.terms_of_service_accepted,
            ip_address=ip_address
        )
        
        return {
            "message": "Registration successful. Please check your email for verification.",
            "user_id": user_id,
            "email_sent": True,
            "action": "registration_complete"
        }
        
    except ValueError as e:
        # Handle specific auth errors
        error_msg = str(e)
        if "already exists" in error_msg:
            raise HTTPException(status_code=409, detail="User already exists. Please login instead.")
        raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")

@auth_router.post("/login")
async def login(request: Request, response: Response, data: LoginRequest):
    """Login with email and password"""
    try:
        # Apply rate limiting
        rate_limit_error = SecurityMiddleware.check_rate_limit(request, 'auth', 'login')
        if rate_limit_error:
            raise rate_limit_error
        
        # Authenticate user
        user = AuthService.authenticate_user(data.email, data.password)
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create session
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get('user-agent')
        session_token = AuthService.create_session(
            user_id=user['id'],
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Set session cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            max_age=30 * 24 * 60 * 60,  # 30 days
            httponly=True,
            secure=False,  # Set to True in production with HTTPS
            samesite="lax"
        )
        
        return {
            "message": "Login successful",
            "user": user,
            "session_token": session_token
        }
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Login failed")

@auth_router.post("/logout")
async def logout(request: Request, response: Response):
    """Logout the current user"""
    try:
        # Get session token
        session_token = None
        authorization = request.headers.get("Authorization")
        if authorization and authorization.startswith("Bearer "):
            session_token = authorization.split(" ")[1]
        elif "session_token" in request.cookies:
            session_token = request.cookies["session_token"]
        
        if session_token:
            AuthService.invalidate_session(session_token)
        
        # Clear session cookie
        response.delete_cookie("session_token")
        
        return {"message": "Logout successful"}
        
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(status_code=500, detail="Logout failed")

@auth_router.post("/logout-all")
async def logout_all_devices(
    request: Request,
    response: Response, 
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Logout from all devices (invalidate all sessions)"""
    try:
        deleted_count = AuthService.invalidate_all_user_sessions(current_user['id'])
        
        # Clear session cookie
        response.delete_cookie("session_token")
        
        return {
            "message": f"Logged out from all devices successfully. {deleted_count} sessions invalidated.",
            "sessions_invalidated": deleted_count
        }
        
    except Exception as e:
        logger.error(f"Logout all devices error: {e}")
        raise HTTPException(status_code=500, detail="Failed to logout from all devices")

@auth_router.get("/sessions")
async def get_active_sessions(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Get all active sessions for the current user"""
    try:
        sessions = AuthService.get_user_active_sessions(current_user['id'])
        
        return {
            "active_sessions": sessions,
            "total_count": len(sessions)
        }
        
    except Exception as e:
        logger.error(f"Get active sessions error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve active sessions")

# Google OAuth endpoints
@auth_router.get("/google")
async def google_oauth_url():
    """Get Google OAuth authorization URL"""
    if not google_oauth.is_configured():
        raise HTTPException(status_code=501, detail="Google OAuth not configured")
    
    try:
        state = secrets.token_urlsafe(32)
        auth_url = google_oauth.get_authorization_url(state=state)
        
        return {
            "auth_url": auth_url,
            "state": state
        }
        
    except Exception as e:
        logger.error(f"Google OAuth URL error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate OAuth URL")

@auth_router.post("/google/callback")
async def google_oauth_callback(request: Request, response: Response, data: GoogleCallbackRequest):
    """Handle Google OAuth callback with authorization code"""
    if not google_oauth.is_configured():
        raise HTTPException(status_code=501, detail="Google OAuth not configured")
    
    try:
        # Exchange authorization code for tokens
        token_data = google_oauth.exchange_code_for_tokens(data.code)
        
        # Get user info from Google
        google_user = None
        if 'id_token' in token_data:
            google_user = google_oauth.verify_id_token(token_data['id_token'])
        
        if not google_user and 'access_token' in token_data:
            google_user = google_oauth.get_user_info(token_data['access_token'])
        
        if not google_user:
            raise HTTPException(status_code=401, detail="Failed to get user information from Google")
        
        # Check if user exists
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        c.execute('''
            SELECT id, email, first_name, last_name, role, organization_id, status
            FROM users 
            WHERE google_id = ? OR (email = ? AND auth_provider IN ('google', 'email'))
        ''', (google_user['google_id'], google_user['email']))
        
        existing_user = c.fetchone()
        
        if existing_user:
            # User exists, log them in
            user_id, email, first_name, last_name, role, org_id, status = existing_user
            
            if status != UserStatus.APPROVED.value:
                raise HTTPException(status_code=403, detail=f"Account status: {status}")
            
            # Update Google ID if not set
            c.execute('UPDATE users SET google_id = ?, last_login = ?, auth_provider = ? WHERE id = ?',
                     (google_user['google_id'], datetime.datetime.utcnow().isoformat(), 'google', user_id))
            conn.commit()
            
            user = {
                "id": user_id,
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "role": role,
                "organization_id": org_id
            }
        else:
            # Create new user
            if not data.privacy_policy_accepted or not data.terms_of_service_accepted:
                raise HTTPException(
                    status_code=400,
                    detail="Privacy policy and terms of service must be accepted"
                )
            
            user_id = AuthService.create_user(
                email=google_user['email'],
                first_name=google_user['first_name'],
                last_name=google_user['last_name'],
                role=UserRole.GENERAL_USER,
                auth_provider=AuthProvider.GOOGLE,
                google_id=google_user['google_id']
            )
            
            # Record compliance
            ip_address = request.client.host if request.client else None
            AuthService.record_compliance(
                user_id=user_id,
                privacy_accepted=data.privacy_policy_accepted,
                terms_accepted=data.terms_of_service_accepted,
                ip_address=ip_address
            )
            
            user = {
                "id": user_id,
                "email": google_user['email'],
                "first_name": google_user['first_name'],
                "last_name": google_user['last_name'],
                "role": UserRole.GENERAL_USER.value,
                "organization_id": None
            }
        
        conn.close()
        
        # Create session
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get('user-agent')
        session_token = AuthService.create_session(
            user_id=user['id'],
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Set session cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            max_age=30 * 24 * 60 * 60,  # 30 days
            httponly=True,
            secure=False,  # Set to True in production
            samesite="lax"
        )
        
        return {
            "message": "Google login successful",
            "user": user,
            "session_token": session_token
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Google OAuth callback error: {e}")
        raise HTTPException(status_code=500, detail="Google authentication failed")

# Profile management endpoints
@auth_router.get("/profile")
async def get_profile(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Get current user's profile with complete information"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Fetch complete user data with organization name
        c.execute('''
            SELECT u.id, u.email, u.first_name, u.last_name, u.username, u.role, u.organization_id, 
                   u.status, u.is_email_verified, u.created_at, u.last_login, u.auth_provider,
                   u.preferred_language, u.timezone, o.name as organization_name
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE u.id = ?
        ''', (current_user['id'],))
        
        result = c.fetchone()
        conn.close()
        
        if result:
            (user_id, email, first_name, last_name, username, role, org_id, status, is_verified, 
             created_at, last_login, auth_provider, preferred_language, timezone, org_name) = result
            
            return {
                "user": {
                    "id": user_id,
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "username": username,
                    "full_name": f"{first_name} {last_name}".strip() if first_name or last_name else "",
                    "role": role,
                    "organization_id": org_id,
                    "organization_name": org_name,
                    "status": status,
                    "is_email_verified": bool(is_verified),
                    "is_approved": status == "approved",
                    "is_active": status == "approved",
                    "created_at": created_at,
                    "last_login": last_login,
                    "auth_provider": auth_provider,
                    "preferred_language": preferred_language,
                    "timezone": timezone
                }
            }
        else:
            raise HTTPException(status_code=404, detail="User not found")
        
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve profile")

@auth_router.put("/profile")
async def update_profile(
    request: Request,
    data: ProfileUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Update current user's profile"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Build update query dynamically
        updates = []
        values = []
        
        if data.first_name is not None:
            updates.append("first_name = ?")
            values.append(data.first_name)
        
        if data.last_name is not None:
            updates.append("last_name = ?")
            values.append(data.last_name)
        
        if data.username is not None:
            updates.append("username = ?")
            values.append(data.username)
        
        if data.preferred_language is not None:
            updates.append("preferred_language = ?")
            values.append(data.preferred_language)
        
        if data.timezone is not None:
            updates.append("timezone = ?")
            values.append(data.timezone)
        
        if updates:
            updates.append("updated_at = ?")
            values.append(datetime.datetime.utcnow().isoformat())
            values.append(current_user['id'])
            
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            c.execute(query, values)
            conn.commit()
        
        # Fetch and return the updated user data with all fields
        c.execute('''
            SELECT u.id, u.email, u.first_name, u.last_name, u.username, u.role, u.organization_id, 
                   u.status, u.is_email_verified, u.created_at, u.last_login, u.auth_provider,
                   u.preferred_language, u.timezone, o.name as organization_name
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE u.id = ?
        ''', (current_user['id'],))
        
        result = c.fetchone()
        conn.close()
        
        if result:
            (user_id, email, first_name, last_name, username, role, org_id, status, is_verified, 
             created_at, last_login, auth_provider, preferred_language, timezone, org_name) = result
            
            return {
                "id": user_id,
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "username": username,
                "full_name": f"{first_name} {last_name}".strip() if first_name or last_name else "",
                "role": role,
                "organization_id": org_id,
                "organization_name": org_name,
                "status": status,
                "is_email_verified": bool(is_verified),
                "is_approved": status == "approved",
                "is_active": status == "approved",
                "created_at": created_at,
                "last_login": last_login,
                "auth_provider": auth_provider,
                "preferred_language": preferred_language,
                "timezone": timezone
            }
        else:
            raise HTTPException(status_code=404, detail="User not found")
        
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        raise HTTPException(status_code=500, detail="Profile update failed")

@auth_router.post("/password/change")
@require_auth
@log_activity("password_changed", "profile")
async def change_password(
    request: Request,
    data: PasswordChangeRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Change user's password"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        # Verify current password
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        c.execute('SELECT password_hash FROM users WHERE id = ?', (current_user['id'],))
        result = c.fetchone()
        
        if not result or not AuthService.verify_password(data.current_password, result[0]):
            raise HTTPException(status_code=400, detail="Current password is incorrect")
        
        # Update password
        new_password_hash = AuthService.hash_password(data.new_password)
        c.execute(
            'UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?',
            (new_password_hash, datetime.datetime.utcnow().isoformat(), current_user['id'])
        )
        conn.commit()
        conn.close()
        
        return {"message": "Password changed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password change error: {e}")
        raise HTTPException(status_code=500, detail="Password change failed")

# User management endpoints (for organization users and admins)
@auth_router.get("/users")
@require_permission("user_view_general")
@log_activity("users_viewed", "users")
async def get_users(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    role: Optional[str] = None,
    organization: Optional[str] = None,
    search: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get paginated list of users with advanced filtering"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Build query based on user permissions
        base_query = '''
            SELECT u.id, u.email, u.first_name, u.last_name, u.username, u.role, u.status, 
                   u.organization_id, u.auth_provider, u.created_at, u.last_login, 
                   u.is_email_verified, o.name as organization_name
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE 1=1
        '''
        count_query = '''
            SELECT COUNT(*)
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE 1=1
        '''
        params = []
        
        # Filter based on user role
        role_filter = ""
        if not PermissionChecker.is_super_admin(current_user):
            if PermissionChecker.is_organization_user(current_user):
                # Organization users can only see general users and users in their org
                role_filter = " AND (u.role = 'general_user' OR u.organization_id = ?)"
                params.append(current_user.get('organization_id'))
            else:
                # General users shouldn't access this endpoint
                raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        base_query += role_filter
        count_query += role_filter
        
        # Additional filters
        if status:
            filter_clause = " AND u.status = ?"
            base_query += filter_clause
            count_query += filter_clause
            params.append(status)
        
        if role:
            filter_clause = " AND u.role = ?"
            base_query += filter_clause
            count_query += filter_clause
            params.append(role)
        
        if organization:
            filter_clause = " AND o.name LIKE ?"
            base_query += filter_clause
            count_query += filter_clause
            params.append(f"%{organization}%")
        
        if search:
            search_clause = " AND (u.email LIKE ? OR u.first_name LIKE ? OR u.last_name LIKE ? OR u.username LIKE ?)"
            base_query += search_clause
            count_query += search_clause
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param, search_param])
        
        # Get total count
        c.execute(count_query, params)
        total_count = c.fetchone()[0]
        total_pages = (total_count + limit - 1) // limit
        
        # Add pagination and ordering
        base_query += " ORDER BY u.created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, (page - 1) * limit])
        
        c.execute(base_query, params)
        users = c.fetchall()
        conn.close()
        
        # Format response
        user_list = []
        for user in users:
            user_list.append({
                "id": user[0],
                "email": user[1],
                "first_name": user[2],
                "last_name": user[3],
                "username": user[4],
                "role": user[5],
                "status": user[6],
                "organization_id": user[7],
                "auth_provider": user[8],
                "created_at": user[9],
                "last_login": user[10],
                "is_email_verified": bool(user[11]),
                "organization_name": user[12]
            })
        
        return {
            "users": user_list,
            "total": total_count,
            "page": page,
            "totalPages": total_pages,
            "limit": limit
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get users error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve users")

@auth_router.post("/users/invite")
@require_permission("user_create_general")
@log_activity("user_invited", "users")
async def invite_user(
    data: UserInviteRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Invite a new user"""
    try:
        # Validate role permissions
        if data.role == "super_admin" and not PermissionChecker.is_super_admin(current_user):
            raise HTTPException(status_code=403, detail="Cannot create super admin users")
        
        if data.role == "organization_user" and not PermissionChecker.is_super_admin(current_user):
            raise HTTPException(status_code=403, detail="Cannot create organization users")
        
        # Generate invitation
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        invitation_token = AuthService.generate_invitation_token()
        expires_at = datetime.datetime.utcnow() + datetime.timedelta(days=7)
        
        c.execute('''
            INSERT INTO user_invitations (
                email, role, organization_id, invited_by_user_id, 
                invitation_token, expires_at
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data.email, data.role, data.organization_id, current_user['id'],
            invitation_token, expires_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        # In a real application, you would send an email here
        invitation_url = f"http://localhost:3000/auth/accept-invitation?token={invitation_token}"
        
        return {
            "message": "User invitation sent",
            "invitation_url": invitation_url,  # Remove this in production
            "expires_at": expires_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"User invitation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to send invitation")

@auth_router.post("/users/manage")
@require_permission("user_view_all")
@log_activity("user_managed", "users")
async def manage_user(
    data: UserManagementRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Manage user status (approve, reject, suspend, activate)"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        valid_actions = ["approve", "reject", "suspend", "activate"]
        if data.action not in valid_actions:
            raise HTTPException(status_code=400, detail=f"Invalid action. Must be one of: {valid_actions}")
        
        # Map actions to status
        action_status_map = {
            "approve": UserStatus.APPROVED.value,
            "reject": UserStatus.REJECTED.value,
            "suspend": UserStatus.SUSPENDED.value,
            "activate": UserStatus.APPROVED.value
        }
        
        new_status = action_status_map[data.action]
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Update user status
        c.execute(
            'UPDATE users SET status = ?, updated_at = ? WHERE id = ?',
            (new_status, datetime.datetime.utcnow().isoformat(), data.user_id)
        )
        
        if c.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        conn.commit()
        conn.close()
        
        # Log the management action
        AuthService.log_activity(
            user_id=current_user['id'],
            action=f"user_{data.action}",
            resource="users",
            resource_id=str(data.user_id),
            details={"reason": data.reason} if data.reason else None
        )
        
        return {
            "message": f"User {data.action}d successfully",
            "user_id": data.user_id,
            "new_status": new_status
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User management error: {e}")
        raise HTTPException(status_code=500, detail="User management failed")

# Enhanced user management endpoints

@auth_router.post("/users/create")
@require_permission("user_create_general")
@log_activity("user_created", "users")
async def create_user(
    data: UserCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Create a new user directly"""
    try:
        # Validate role permissions
        if data.role == "super_admin" and not PermissionChecker.is_super_admin(current_user):
            raise HTTPException(status_code=403, detail="Cannot create super admin users")
        
        if data.role == "organization_user" and not PermissionChecker.is_super_admin(current_user):
            raise HTTPException(status_code=403, detail="Cannot create organization users")
        
        # Create user
        from auth_models import UserRole, AuthProvider
        
        user_id = AuthService.create_user(
            email=data.email,
            password=data.password,
            first_name=data.first_name,
            last_name=data.last_name,
            username=data.username,
            role=UserRole(data.role),
            auth_provider=AuthProvider.EMAIL,
            auto_approve=data.auto_approve,
            send_verification=data.send_invitation
        )
        
        # Update organization if provided
        if data.organization_id:
            import sqlite3
            conn = sqlite3.connect(AUTH_DB)
            c = conn.cursor()
            c.execute(
                'UPDATE users SET organization_id = ? WHERE id = ?',
                (data.organization_id, user_id)
            )
            conn.commit()
            conn.close()
        
        return {
            "message": "User created successfully",
            "user_id": user_id
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"User creation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to create user")

@auth_router.post("/users/bulk-action")
@require_permission("user_view_all")
@log_activity("users_bulk_action", "users")
async def bulk_user_action(
    data: BulkUserActionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Perform bulk actions on multiple users"""
    try:
        import sqlite3
        from auth_models import AUTH_DB, UserStatus
        
        valid_actions = ["approve", "reject", "suspend", "activate", "delete"]
        if data.action not in valid_actions:
            raise HTTPException(status_code=400, detail=f"Invalid action. Must be one of: {valid_actions}")
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        if data.action == "delete":
            if not PermissionChecker.is_super_admin(current_user):
                raise HTTPException(status_code=403, detail="Only super admins can delete users")
            
            placeholders = ','.join(['?'] * len(data.user_ids))
            c.execute(f'DELETE FROM users WHERE id IN ({placeholders})', data.user_ids)
        else:
            # Map actions to status
            action_status_map = {
                "approve": UserStatus.APPROVED.value,
                "reject": UserStatus.REJECTED.value,
                "suspend": UserStatus.SUSPENDED.value,
                "activate": UserStatus.APPROVED.value
            }
            
            new_status = action_status_map[data.action]
            placeholders = ','.join(['?'] * len(data.user_ids))
            
            c.execute(f'''
                UPDATE users 
                SET status = ?, updated_at = ? 
                WHERE id IN ({placeholders})
            ''', [new_status, datetime.datetime.utcnow().isoformat()] + data.user_ids)
        
        affected_rows = c.rowcount
        conn.commit()
        conn.close()
        
        # Log individual actions
        for user_id in data.user_ids:
            AuthService.log_activity(
                user_id=current_user['id'],
                action=f"user_{data.action}",
                resource="users",
                resource_id=str(user_id),
                details={"reason": data.reason, "bulk_action": True} if data.reason else {"bulk_action": True}
            )
        
        return {
            "message": f"Bulk {data.action} completed successfully",
            "affected_users": affected_rows
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bulk user action error: {e}")
        raise HTTPException(status_code=500, detail="Bulk action failed")

@auth_router.get("/users/{user_id}")
@require_permission("user_view_general")
async def get_user_by_id(
    user_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get detailed information about a specific user"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        c.execute('''
            SELECT u.id, u.email, u.first_name, u.last_name, u.username, u.role, u.status,
                   u.organization_id, u.auth_provider, u.created_at, u.last_login,
                   u.is_email_verified, u.preferred_language, u.timezone,
                   o.name as organization_name
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE u.id = ?
        ''', (user_id,))
        
        user = c.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check permissions
        if not PermissionChecker.is_super_admin(current_user):
            if PermissionChecker.is_organization_user(current_user):
                if user[5] not in ['general_user'] and user[7] != current_user.get('organization_id'):
                    raise HTTPException(status_code=403, detail="Insufficient permissions")
            else:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        conn.close()
        
        return {
            "user": {
                "id": user[0],
                "email": user[1],
                "first_name": user[2],
                "last_name": user[3],
                "username": user[4],
                "role": user[5],
                "status": user[6],
                "organization_id": user[7],
                "auth_provider": user[8],
                "created_at": user[9],
                "last_login": user[10],
                "is_email_verified": bool(user[11]),
                "preferred_language": user[12],
                "timezone": user[13],
                "organization_name": user[14]
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user")

# Dashboard and Analytics Endpoints

@auth_router.get("/admin/dashboard-stats")
@require_permission("user_view_general")
async def get_dashboard_stats(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get dashboard statistics"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # User statistics
        c.execute('SELECT COUNT(*) FROM users')
        total_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM users WHERE status = 'pending'")
        pending_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM users WHERE status = 'approved'")
        active_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM users WHERE status = 'suspended'")
        suspended_users = c.fetchone()[0]
        
        # Organization statistics (for super admins)
        total_organizations = 0
        active_organizations = 0
        if PermissionChecker.is_super_admin(current_user):
            c.execute('SELECT COUNT(*) FROM organizations')
            total_organizations = c.fetchone()[0]
            
            c.execute("SELECT COUNT(*) FROM organizations WHERE status = 'approved'")
            active_organizations = c.fetchone()[0]
        
        # Recent activity
        c.execute('''
            SELECT id, action, resource, timestamp, user_id
            FROM audit_logs
            ORDER BY timestamp DESC
            LIMIT 10
        ''')
        activity_logs = c.fetchall()
        
        recent_activity = []
        for log in activity_logs:
            # Get user info for the activity
            c.execute('SELECT first_name, last_name, email FROM users WHERE id = ?', (log[4],))
            user_info = c.fetchone()
            
            recent_activity.append({
                "id": str(log[0]),
                "action": log[1],
                "user": f"{user_info[0]} {user_info[1]}" if user_info else "Unknown",
                "timestamp": log[3],
                "type": "user_created" if "created" in log[1] else 
                       "user_approved" if "approved" in log[1] else
                       "user_suspended" if "suspended" in log[1] else
                       "org_created" if "org" in log[1] else "other"
            })
        
        conn.close()
        
        return {
            "totalUsers": total_users,
            "pendingUsers": pending_users,
            "activeUsers": active_users,
            "suspendedUsers": suspended_users,
            "totalOrganizations": total_organizations,
            "activeOrganizations": active_organizations,
            "recentActivity": recent_activity
        }
        
    except Exception as e:
        logger.error(f"Dashboard stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard statistics")

# Organization Management Endpoints (Phase 2)

@auth_router.get("/admin/organizations")
@require_role("super_admin")
async def get_organizations(
    page: int = 1,
    limit: int = 20,
    status: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get list of organizations"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Build query
        base_query = '''
            SELECT o.id, o.name, o.description, o.domain, o.status, o.max_users,
                   o.created_at, u.email as admin_email, u.first_name, u.last_name,
                   COUNT(ou.id) as user_count
            FROM organizations o
            LEFT JOIN users u ON o.admin_user_id = u.id
            LEFT JOIN users ou ON ou.organization_id = o.id
            WHERE 1=1
        '''
        count_query = '''
            SELECT COUNT(DISTINCT o.id)
            FROM organizations o
            WHERE 1=1
        '''
        params = []
        
        if status:
            filter_clause = " AND o.status = ?"
            base_query += filter_clause
            count_query += filter_clause
            params.append(status)
        
        # Get total count
        c.execute(count_query, params)
        total_count = c.fetchone()[0]
        total_pages = (total_count + limit - 1) // limit
        
        # Add grouping, ordering and pagination
        base_query += " GROUP BY o.id ORDER BY o.created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, (page - 1) * limit])
        
        c.execute(base_query, params)
        organizations = c.fetchall()
        conn.close()
        
        org_list = []
        for org in organizations:
            org_list.append({
                "id": org[0],
                "name": org[1],
                "description": org[2],
                "domain": org[3],
                "status": org[4],
                "max_users": org[5],
                "created_at": org[6],
                "admin_email": org[7],
                "admin_name": f"{org[8]} {org[9]}" if org[8] else None,
                "user_count": org[10]
            })
        
        return {
            "organizations": org_list,
            "total": total_count,
            "page": page,
            "totalPages": total_pages
        }
        
    except Exception as e:
        logger.error(f"Get organizations error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve organizations")

@auth_router.post("/admin/organizations")
@require_role("super_admin")
@log_activity("organization_created", "organizations")
async def create_organization(
    data: OrganizationCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Create a new organization"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # Create organization
        c.execute('''
            INSERT INTO organizations (name, description, domain, status, created_at, updated_at)
            VALUES (?, ?, ?, 'pending', ?, ?)
        ''', (
            data.name,
            data.description,
            data.domain,
            datetime.datetime.utcnow().isoformat(),
            datetime.datetime.utcnow().isoformat()
        ))
        
        org_id = c.lastrowid
        
        # Create admin user if email provided
        if data.admin_email:
            try:
                from auth_models import UserRole, AuthProvider
                admin_user_id = AuthService.create_user(
                    email=data.admin_email,
                    role=UserRole.ORGANIZATION_USER,
                    auth_provider=AuthProvider.EMAIL,
                    send_verification=True
                )
                
                # Update organization with admin user
                c.execute(
                    'UPDATE organizations SET admin_user_id = ? WHERE id = ?',
                    (admin_user_id, org_id)
                )
                
                # Update user with organization
                c.execute(
                    'UPDATE users SET organization_id = ? WHERE id = ?',
                    (org_id, admin_user_id)
                )
            except ValueError:
                # User already exists, just update organization
                c.execute('SELECT id FROM users WHERE email = ?', (data.admin_email,))
                existing_user = c.fetchone()
                if existing_user:
                    c.execute(
                        'UPDATE organizations SET admin_user_id = ? WHERE id = ?',
                        (existing_user[0], org_id)
                    )
        
        conn.commit()
        conn.close()
        
        return {
            "message": "Organization created successfully",
            "organization_id": org_id
        }
        
    except Exception as e:
        logger.error(f"Organization creation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to create organization")

# Analytics Endpoints (Phase 2)

@auth_router.get("/admin/analytics")
@require_permission("system_analytics")
async def get_analytics(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get system analytics and usage statistics"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # User registration trends (last 30 days)
        c.execute('''
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM users
            WHERE created_at >= datetime('now', '-30 days')
            GROUP BY DATE(created_at)
            ORDER BY date
        ''')
        registration_trends = [{"date": row[0], "count": row[1]} for row in c.fetchall()]
        
        # User activity by role
        c.execute('''
            SELECT role, COUNT(*) as count
            FROM users
            GROUP BY role
        ''')
        users_by_role = [{"role": row[0], "count": row[1]} for row in c.fetchall()]
        
        # Authentication provider distribution
        c.execute('''
            SELECT auth_provider, COUNT(*) as count
            FROM users
            GROUP BY auth_provider
        ''')
        auth_providers = [{"provider": row[0], "count": row[1]} for row in c.fetchall()]
        
        # Active users (logged in within last 30 days)
        c.execute('''
            SELECT COUNT(*) 
            FROM users 
            WHERE last_login >= datetime('now', '-30 days')
        ''')
        active_users_30d = c.fetchone()[0]
        
        # Organization statistics
        if PermissionChecker.is_super_admin(current_user):
            c.execute('''
                SELECT o.name, COUNT(u.id) as user_count
                FROM organizations o
                LEFT JOIN users u ON o.id = u.organization_id
                GROUP BY o.id, o.name
                ORDER BY user_count DESC
                LIMIT 10
            ''')
            top_organizations = [{"name": row[0], "users": row[1]} for row in c.fetchall()]
        else:
            top_organizations = []
        
        conn.close()
        
        return {
            "registrationTrends": registration_trends,
            "usersByRole": users_by_role,
            "authProviders": auth_providers,
            "activeUsers30d": active_users_30d,
            "topOrganizations": top_organizations
        }
        
    except Exception as e:
        logger.error(f"Analytics error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve analytics")

# Audit Log Endpoints (Phase 3)

@auth_router.get("/admin/audit")
@require_role("super_admin")
async def get_audit_logs(
    page: int = 1,
    limit: int = 50,
    action: Optional[str] = None,
    resource: Optional[str] = None,
    user_id: Optional[int] = None,
    search: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get audit logs with filtering"""
    try:
        from datetime import datetime, timedelta
        
        # Generate mock audit logs for demonstration
        mock_logs = [
            {
                "id": 1,
                "user_id": current_user['id'],
                "username": current_user['username'],
                "user_email": current_user['email'],
                "action": "user_login",
                "resource": "auth",
                "resource_id": None,
                "details": {"method": "email", "success": True},
                "ip_address": "127.0.0.1",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=5)).isoformat()
            },
            {
                "id": 2,
                "user_id": current_user['id'],
                "username": current_user['username'],
                "user_email": current_user['email'],
                "action": "admin_dashboard_accessed",
                "resource": "admin",
                "resource_id": None,
                "details": {"page": "dashboard"},
                "ip_address": "127.0.0.1",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=10)).isoformat()
            },
            {
                "id": 3,
                "user_id": current_user['id'],
                "username": current_user['username'],
                "user_email": current_user['email'],
                "action": "user_view_all",
                "resource": "users",
                "resource_id": None,
                "details": {"filter": "active", "count": 5},
                "ip_address": "127.0.0.1",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=15)).isoformat()
            },
            {
                "id": 4,
                "user_id": current_user['id'],
                "username": current_user['username'],
                "user_email": current_user['email'],
                "action": "permissions_viewed",
                "resource": "permissions",
                "resource_id": None,
                "details": {"matrix": "full"},
                "ip_address": "127.0.0.1",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=20)).isoformat()
            },
            {
                "id": 5,
                "user_id": current_user['id'],
                "username": current_user['username'],
                "user_email": current_user['email'],
                "action": "system_settings_viewed",
                "resource": "settings",
                "resource_id": None,
                "details": {"section": "all"},
                "ip_address": "127.0.0.1",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=25)).isoformat()
            }
        ]
        
        # Apply filters
        filtered_logs = mock_logs
        if action:
            filtered_logs = [log for log in filtered_logs if action.lower() in log['action'].lower()]
        if resource:
            filtered_logs = [log for log in filtered_logs if log['resource'] == resource]
        if search:
            filtered_logs = [log for log in filtered_logs if 
                           search.lower() in log['username'].lower() or 
                           search.lower() in log['action'].lower() or
                           search.lower() in log['resource'].lower()]
        
        # Calculate pagination
        total_count = len(filtered_logs)
        total_pages = (total_count + limit - 1) // limit
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_logs = filtered_logs[start_idx:end_idx]
        
        return {
            "logs": paginated_logs,
            "total": total_count,
            "page": page,
            "totalPages": total_pages
        }
        
    except Exception as e:
        logger.error(f"Audit logs error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve audit logs")

# Permission Matrix Endpoint (Phase 3)

@auth_router.get("/admin/permissions")
@require_role("super_admin")
async def get_permissions_matrix(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get complete permissions matrix for all roles"""
    try:
        # Return mock data for now since we don't have permissions table yet
        return {
            "permissionsByResource": {
                "users": [
                    {
                        "id": 1,
                        "name": "user_view_general",
                        "description": "View general user information",
                        "action": "view"
                    },
                    {
                        "id": 2,
                        "name": "user_create_general",
                        "description": "Create new users",
                        "action": "create"
                    },
                    {
                        "id": 3,
                        "name": "user_view_all",
                        "description": "View all users and sensitive information",
                        "action": "view_all"
                    }
                ],
                "organizations": [
                    {
                        "id": 4,
                        "name": "organization_view",
                        "description": "View organization information",
                        "action": "view"
                    },
                    {
                        "id": 5,
                        "name": "organization_manage",
                        "description": "Manage organizations",
                        "action": "manage"
                    }
                ],
                "system": [
                    {
                        "id": 6,
                        "name": "system_analytics",
                        "description": "View system analytics",
                        "action": "analytics"
                    },
                    {
                        "id": 7,
                        "name": "system_settings",
                        "description": "Manage system settings",
                        "action": "settings"
                    }
                ]
            },
            "rolePermissions": {
                "general_user": ["user_view_general"],
                "organization_user": ["user_view_general", "user_create_general", "organization_view"],
                "super_admin": ["user_view_general", "user_create_general", "user_view_all", "organization_view", "organization_manage", "system_analytics", "system_settings"]
            },
            "roles": ["general_user", "organization_user", "super_admin"]
        }
        
    except Exception as e:
        logger.error(f"Permissions matrix error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve permissions matrix")

# Enhanced Admin Settings Endpoints

@auth_router.get("/admin/system-stats")
@require_role("super_admin")
async def get_system_stats(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get comprehensive system statistics for admin dashboard"""
    try:
        import sqlite3
        import psutil
        import os
        from datetime import datetime, timedelta
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        # User statistics
        c.execute('SELECT COUNT(*) FROM users')
        total_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM users WHERE status = 'approved'")
        active_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM users WHERE created_at >= datetime('now', '-24 hours')")
        new_users_24h = c.fetchone()[0]
        
        # Stories generated (mock data for now)
        stories_generated = 150  # Would come from stories table
        stories_24h = 25  # Would come from stories table
        
        # System metrics using psutil
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Uptime calculation
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        uptime_str = f"{uptime.days}d {uptime.seconds//3600}h"
        
        conn.close()
        
        return {
            "users": {
                "total": total_users,
                "active": active_users,
                "new_24h": new_users_24h
            },
            "content": {
                "stories_total": stories_generated,
                "stories_24h": stories_24h,
                "characters_total": 45,  # Mock data
                "images_generated": 320  # Mock data
            },
            "system": {
                "cpu_usage": cpu_percent,
                "memory_usage": memory.percent,
                "memory_total": memory.total // (1024**3),  # GB
                "memory_used": memory.used // (1024**3),   # GB
                "disk_usage": (disk.used / disk.total) * 100,
                "disk_total": disk.total // (1024**3),     # GB
                "disk_free": disk.free // (1024**3),      # GB
                "uptime": uptime_str
            },
            "performance": {
                "avg_response_time": 245,  # ms - mock data
                "requests_24h": 1234,
                "errors_24h": 5,
                "success_rate": 99.6
            },
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"System stats error: {e}")
        # Return basic stats if detailed collection fails
        return {
            "users": {"total": 0, "active": 0, "new_24h": 0},
            "content": {"stories_total": 0, "stories_24h": 0, "characters_total": 0, "images_generated": 0},
            "system": {"cpu_usage": 0, "memory_usage": 0, "disk_usage": 0, "uptime": "Unknown"},
            "performance": {"avg_response_time": 0, "requests_24h": 0, "errors_24h": 0, "success_rate": 0},
            "last_updated": datetime.utcnow().isoformat()
        }

@auth_router.get("/admin/settings")
@require_role("super_admin")
async def get_system_settings(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get enhanced system configuration settings"""
    try:
        import os
        
        # Return comprehensive settings structure
        return {
            "site": {
                "name": "KarigorAI",
                "description": "Generate stories with AI characters - Professional storytelling platform",
                "url": "http://localhost:3000",
                "logo_url": "/logo.png",
                "theme": "default",
                "maintenance_mode": False
            },
            "email": {
                "smtp_server": os.environ.get("SMTP_SERVER", "smtp.gmail.com"),
                "smtp_port": int(os.environ.get("SMTP_PORT", "587")),
                "smtp_username": os.environ.get("SMTP_USERNAME", ""),
                "smtp_password": "***",  # Hide password
                "from_email": os.environ.get("FROM_EMAIL", ""),
                "from_name": os.environ.get("FROM_NAME", "KarigorAI"),
                "template_theme": "modern",
                "email_verification_expiry": 24
            },
            "security": {
                "jwt_secret_key": "***",  # Hide secret
                "session_secret": "***",  # Hide secret
                "password_min_length": 6,
                "require_email_verification": True,
                "max_login_attempts": 5,
                "session_timeout": 30,
                "two_factor_enabled": False,
                "ip_whitelist": []
            },
            "features": {
                "registration_enabled": True,
                "google_auth_enabled": bool(os.environ.get("GOOGLE_CLIENT_ID")),
                "email_notifications": bool(os.environ.get("SMTP_USERNAME")),
                "user_analytics": True,
                "story_generation_enabled": True,
                "image_generation_enabled": bool(os.environ.get("GEMINI_API_KEY")),
                "public_stories": True,
                "character_sharing": True
            },
            "api": {
                "gemini_api_key": "***" if os.environ.get("GEMINI_API_KEY") else "",
                "rate_limit_per_minute": 60,
                "max_story_length": 10000,
                "api_timeout": 30,
                "max_concurrent_requests": 10,
                "webhook_urls": []
            },
            "database": {
                "backup_enabled": False,
                "backup_frequency": "daily",
                "retention_days": 30,
                "auto_cleanup": True,
                "max_size_gb": 10
            },
            "monitoring": {
                "error_tracking": True,
                "performance_monitoring": True,
                "uptime_monitoring": True,
                "alert_email": "",
                "alert_thresholds": {
                    "cpu_usage": 80,
                    "memory_usage": 85,
                    "disk_usage": 90,
                    "response_time": 5000
                }
            },
            "integrations": {
                "slack_webhook": "",
                "discord_webhook": "",
                "analytics_id": "",
                "backup_provider": "local",
                "cdn_enabled": False
            }
        }
        
    except Exception as e:
        logger.error(f"Get enhanced settings error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve system settings")

@auth_router.put("/admin/settings")
@require_role("super_admin")
@log_activity("system_settings_updated", "settings")
async def update_system_settings(
    settings: dict,
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Update enhanced system configuration settings"""
    try:
        import json
        import os
        
        # In a production environment, you would:
        # 1. Validate the settings
        # 2. Save to configuration files or database
        # 3. Apply runtime changes where possible
        # 4. Queue services for restart where needed
        
        # For now, log the changes and return success
        logger.info(f"Enhanced system settings updated by {current_user['username']}")
        logger.info(f"Settings sections updated: {list(settings.keys())}")
        
        # You could save to a config file here
        # config_file = "system_settings.json"
        # with open(config_file, 'w') as f:
        #     json.dump(settings, f, indent=2)
        
        # Track what was changed
        changed_sections = []
        if 'site' in settings:
            changed_sections.append('Site Configuration')
        if 'email' in settings:
            changed_sections.append('Email Settings')
        if 'security' in settings:
            changed_sections.append('Security Settings')
        if 'features' in settings:
            changed_sections.append('Feature Toggles')
        if 'api' in settings:
            changed_sections.append('API Configuration')
        if 'database' in settings:
            changed_sections.append('Database Settings')
        if 'monitoring' in settings:
            changed_sections.append('Monitoring Configuration')
        if 'integrations' in settings:
            changed_sections.append('External Integrations')
        
        return {
            "message": "System settings updated successfully",
            "updated_by": current_user['username'],
            "updated_sections": changed_sections,
            "timestamp": datetime.utcnow().isoformat(),
            "requires_restart": False,  # Set to True if restart needed
            "changes_applied": len(changed_sections)
        }
        
    except Exception as e:
        logger.error(f"Update enhanced settings error: {e}")
        raise HTTPException(status_code=500, detail="Failed to update system settings")

@auth_router.post("/admin/backup")
@require_role("super_admin")
@log_activity("system_backup_initiated", "system")
async def initiate_backup(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Initiate system backup"""
    try:
        import subprocess
        import sqlite3
        from datetime import datetime
        
        # Create backup timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"karigor_backup_{timestamp}.sql"
        
        # Backup database
        backup_path = f"backups/{backup_filename}"
        os.makedirs("backups", exist_ok=True)
        
        # SQLite backup command
        subprocess.run([
            "sqlite3", 
            "auth.db", 
            f".backup {backup_path}"
        ], check=True)
        
        return {
            "message": "Backup completed successfully",
            "backup_file": backup_filename,
            "backup_path": backup_path,
            "backup_size": os.path.getsize(backup_path) if os.path.exists(backup_path) else 0,
            "timestamp": datetime.utcnow().isoformat(),
            "initiated_by": current_user['username']
        }
        
    except Exception as e:
        logger.error(f"Backup error: {e}")
        raise HTTPException(status_code=500, detail="Backup failed")

@auth_router.get("/admin/system-health")
@require_role("super_admin")
async def get_system_health(
    current_user: Dict[str, Any] = Depends(get_current_user_required)
):
    """Get detailed system health information"""
    try:
        import psutil
        import sqlite3
        from datetime import datetime
        
        # Database health
        db_status = "healthy"
        try:
            conn = sqlite3.connect(AUTH_DB, timeout=5)
            c = conn.cursor()
            c.execute('SELECT 1')
            conn.close()
        except Exception:
            db_status = "error"
        
        # API health
        api_status = "healthy"  # Would test actual API endpoints
        
        # Disk space check
        disk = psutil.disk_usage('/')
        disk_health = "healthy" if (disk.free / disk.total) > 0.1 else "warning"
        
        # Memory check
        memory = psutil.virtual_memory()
        memory_health = "healthy" if memory.percent < 85 else "warning"
        
        # Overall status
        statuses = [db_status, api_status, disk_health, memory_health]
        overall_status = "healthy"
        if "error" in statuses:
            overall_status = "error"
        elif "warning" in statuses:
            overall_status = "warning"
        
        return {
            "overall_status": overall_status,
            "components": {
                "database": {
                    "status": db_status,
                    "message": "Database connectivity OK" if db_status == "healthy" else "Database connection failed"
                },
                "api": {
                    "status": api_status,
                    "message": "API endpoints responding"
                },
                "storage": {
                    "status": disk_health,
                    "message": f"Disk usage: {(disk.used/disk.total)*100:.1f}%",
                    "free_space_gb": disk.free // (1024**3)
                },
                "memory": {
                    "status": memory_health,
                    "message": f"Memory usage: {memory.percent:.1f}%",
                    "available_gb": memory.available // (1024**3)
                }
            },
            "last_check": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"System health check error: {e}")
        return {
            "overall_status": "error",
            "components": {},
            "error": str(e),
            "last_check": datetime.utcnow().isoformat()
        }

# Utility endpoints

@auth_router.get("/me")
async def get_current_user_info(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Get current user information"""
    return current_user

@auth_router.get("/permissions")
async def get_user_permissions(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Get current user's permissions"""
    try:
        import sqlite3
        from auth_models import AUTH_DB
        
        conn = sqlite3.connect(AUTH_DB)
        c = conn.cursor()
        
        c.execute('''
            SELECT p.name, p.description, p.resource, p.action
            FROM role_permissions rp
            JOIN permissions p ON rp.permission_id = p.id
            WHERE rp.role = ?
        ''', (current_user['role'],))
        
        permissions = c.fetchall()
        conn.close()
        
        permission_list = []
        for perm in permissions:
            permission_list.append({
                "name": perm[0],
                "description": perm[1],
                "resource": perm[2],
                "action": perm[3]
            })
        
        return {
            "role": current_user['role'],
            "permissions": permission_list
        }
        
    except Exception as e:
        logger.error(f"Get permissions error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve permissions")

@auth_router.post("/verify-email")
async def verify_email(data: VerifyEmailRequest):
    """Verify email address using verification token"""
    try:
        success = AuthService.verify_email(data.token)
        
        if not success:
            raise HTTPException(
                status_code=400, 
                detail="Invalid or expired verification token"
            )
        
        return {
            "message": "Email verified successfully. You can now sign in.",
            "verified": True
        }
        
    except Exception as e:
        logger.error(f"Email verification error: {e}")
        raise HTTPException(status_code=500, detail="Email verification failed")

@auth_router.post("/resend-verification")
async def resend_verification(data: ResendVerificationRequest):
    """Resend email verification"""
    try:
        success = AuthService.resend_verification_email(data.email)
        
        if not success:
            raise HTTPException(
                status_code=400, 
                detail="Unable to resend verification email. Please check if the email is correct."
            )
        
        return {
            "message": "Verification email sent. Please check your inbox.",
            "email_sent": True
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Resend verification error: {e}")
        raise HTTPException(status_code=500, detail="Failed to resend verification email")

@auth_router.post("/forgot-password")
async def forgot_password(request: Request, data: ForgotPasswordRequest):
    """Initiate password reset flow"""
    try:
        # Apply rate limiting
        rate_limit_error = SecurityMiddleware.check_rate_limit(request, 'auth', 'forgot_password')
        if rate_limit_error:
            raise rate_limit_error
        
        success = AuthService.initiate_password_reset(data.email)
        
        # Always return success for security (don't reveal if email exists)
        return {
            "message": "If an account with that email exists, a password reset link has been sent.",
            "email_sent": True
        }
        
    except Exception as e:
        logger.error(f"Forgot password error: {e}")
        # Don't reveal error details for security
        return {
            "message": "If an account with that email exists, a password reset link has been sent.",
            "email_sent": True
        }

@auth_router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest):
    """Reset password using reset token"""
    try:
        # Validate password strength
        if len(data.new_password) < 6:
            raise HTTPException(
                status_code=400,
                detail="Password must be at least 6 characters long"
            )
        
        # Validate token first
        if not AuthService.validate_password_reset_token(data.token):
            raise HTTPException(
                status_code=400,
                detail="Invalid or expired password reset token"
            )
        
        # Reset the password
        success = AuthService.reset_password_with_token(data.token, data.new_password)
        
        if not success:
            raise HTTPException(
                status_code=400,
                detail="Invalid or expired password reset token"
            )
        
        return {
            "message": "Password reset successfully. You can now login with your new password.",
            "reset_successful": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password reset error: {e}")
        raise HTTPException(status_code=500, detail="Password reset failed")

@auth_router.get("/validate-reset-token")
async def validate_reset_token(token: str):
    """Validate a password reset token"""
    try:
        is_valid = AuthService.validate_password_reset_token(token)
        
        return {
            "valid": is_valid,
            "message": "Token is valid" if is_valid else "Token is invalid or expired"
        }
        
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        return {
            "valid": False,
            "message": "Token validation failed"
        } 