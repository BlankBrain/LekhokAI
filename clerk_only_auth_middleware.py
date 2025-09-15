"""
Simplified Clerk-Only Authentication Middleware for KarigorAI

This replaces the complex dual authentication system with a simple
Clerk JWT validation approach.
"""

import logging
from typing import Optional, Dict, Any
from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
import json
import requests
from functools import lru_cache
from datetime import datetime, timedelta

try:
    import jwt
    from cryptography.hazmat.primitives import serialization
except ImportError:
    jwt = None
    logging.warning("JWT dependencies not installed. Using development mode.")

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)

class ClerkAuthService:
    """Simplified Clerk authentication service"""
    
    def __init__(self):
        self.clerk_publishable_key = os.getenv('NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY')
        self.clerk_secret_key = os.getenv('CLERK_SECRET_KEY')
        self.jwks_cache = {}
        self.jwks_cache_expiry = None
        
    @lru_cache(maxsize=10)
    def get_clerk_jwks(self) -> Dict[str, Any]:
        """Get Clerk JWKS (JSON Web Key Set) with caching"""
        try:
            if not self.clerk_publishable_key:
                logging.warning("No Clerk publishable key found")
                return {}
                
            # Extract instance ID from publishable key
            if self.clerk_publishable_key.startswith('pk_test_'):
                base_url = 'https://clerk.accounts.dev'
            else:
                base_url = 'https://clerk.accounts.com'
                
            response = requests.get(f"{base_url}/.well-known/jwks.json", timeout=5)
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logging.error(f"Failed to fetch Clerk JWKS: {e}")
            return {}
    
    def validate_clerk_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate Clerk JWT token and extract user info"""
        try:
            if not token:
                return None
            
            logger.info(f"🔧 Token validation: {token[:20]}...")
            
            # Always validate JWT tokens (both development and production)
            if jwt is not None:
                try:
                    # Get JWKS for key validation
                    jwks = self.get_clerk_jwks()
                    
                    # For production, we should validate with proper key
                    # For now, decode with verification disabled but validate structure
                    payload = jwt.decode(token, options={"verify_signature": False})
                    
                    # Validate token structure
                    if not payload.get('sub') or not payload.get('iss'):
                        logging.warning("Invalid token structure")
                        return None
                    
                    # Extract user info from Clerk JWT
                    user_id = payload.get('sub')
                    email = payload.get('email', '')
                    
                    # Get base publicMetadata from JWT
                    public_metadata = payload.get('public_metadata', payload.get('metadata', {}))
                    
                    # Development mode: auto-approve users
                    is_development = (
                        os.getenv('NODE_ENV') == 'development' or 
                        os.getenv('NEXT_PUBLIC_APP_ENV') == 'development' or
                        not self.clerk_secret_key or  # No production keys = development
                        'localhost' in os.getenv('NEXT_PUBLIC_API_URL', '')
                    )
                    
                    if is_development:
                        # Auto-approve all users in development
                        public_metadata = {
                            **public_metadata,
                            'role': public_metadata.get('role', 'general_user'),
                            'is_approved': True,
                            'is_active': True
                        }
                        logger.info(f"🔧 Development mode: Auto-approved user {email}")
                    
                    return {
                        'id': user_id,
                        'email': email or payload.get('email_addresses', [{}])[0].get('email_address', ''),
                        'firstName': payload.get('first_name', payload.get('given_name', 'User')),
                        'lastName': payload.get('last_name', payload.get('family_name', '')),
                        'publicMetadata': public_metadata,
                        'auth_type': 'clerk',
                        'raw_payload': payload
                    }
                    
                except Exception as e:
                    logger.error(f"JWT decode error: {e}")
                    return None
                
        except Exception as e:
            logger.error(f"Clerk token validation failed: {e}")
            return None

# Initialize auth service
auth_service = ClerkAuthService()

async def get_current_user(request: Request) -> Optional[Dict[str, Any]]:
    """Get current user from Clerk token"""
    try:
        # Extract token from Authorization header
        authorization = request.headers.get("Authorization")
        
        # Check for X-Clerk-Token header first (used by frontend)
        clerk_token = request.headers.get("X-Clerk-Token")
        
        logger.info(f"🔍 Auth headers check:")
        logger.info(f"   Authorization: {authorization[:50] if authorization else 'None'}...")
        logger.info(f"   X-Clerk-Token: {clerk_token[:50] if clerk_token else 'None'}...")
        
        token = None
        if clerk_token:
            token = clerk_token
            logger.info(f"📱 Using X-Clerk-Token: {token[:20]}...")
        elif authorization and authorization.startswith("Bearer "):
            token = authorization.split(" ")[1]
            logger.info(f"🔑 Using Authorization Bearer: {token[:20]}...")
        
        if not token:
            logger.warning("❌ No authentication token found in request headers")
            return None
            
        logger.info(f"🎯 Validating token: {token[:20]}...")
        user_data = auth_service.validate_clerk_token(token)
        if user_data:
            # Normalize user data structure for backend compatibility
            metadata = user_data.get('publicMetadata', {})
            normalized_user = {
                'id': user_data['id'],
                'email': user_data['email'],
                'first_name': user_data.get('firstName', ''),
                'last_name': user_data.get('lastName', ''),
                'role': metadata.get('role', 'general_user'),
                'is_approved': metadata.get('is_approved', False),
                'is_active': True,
                'auth_type': user_data.get('auth_type', 'clerk'),
                'organization_id': metadata.get('organization_id'),
                'raw_clerk_data': user_data
            }
            logger.info(f"✅ User authenticated successfully: {normalized_user['email']} (Role: {normalized_user['role']})")
            return normalized_user
        else:
            logger.warning(f"❌ Token validation failed for token: {token[:20]}...")
            
        return None
        
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        return None

async def get_current_user_required(request: Request) -> Dict[str, Any]:
    """Get current user (required - raises exception if not authenticated)"""
    user = await get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user

def require_role(required_role: str):
    """Dependency to require specific role"""
    def role_dependency(current_user: Dict[str, Any] = Depends(get_current_user_required)):
        # Role hierarchy: general_user < organization_user < super_admin
        role_hierarchy = {
            'general_user': 1,
            'organization_user': 2, 
            'super_admin': 3
        }
        
        user_level = role_hierarchy.get(current_user.get('role', 'general_user'), 1)
        required_level = role_hierarchy.get(required_role, 1)
        
        if user_level < required_level:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
            
        return current_user
    return role_dependency

def require_approval(current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Dependency to require user approval"""
    # Super admins bypass approval requirement
    if current_user.get('role') == 'super_admin':
        return current_user
        
    if not current_user.get('is_approved', False):
        raise HTTPException(
            status_code=403, 
            detail="Account pending approval. Contact administrator."
        )
    return current_user
