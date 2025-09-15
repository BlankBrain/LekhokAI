#!/usr/bin/env python3
"""
KarigorAI Migration Script: Backend Auth → Clerk-Only

This script migrates the existing authentication system to use only Clerk,
eliminating the need for dual authentication management.

Usage:
    python migrate_to_clerk_only.py --dry-run    # Preview migration
    python migrate_to_clerk_only.py --execute    # Execute migration
    python migrate_to_clerk_only.py --cleanup    # Remove old auth files
"""

import sqlite3
import json
import os
import argparse
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database files
AUTH_DB = 'auth.db'
HISTORY_DB = 'history.db'
MAIN_DB = 'lekhok.db'

class ClerkMigration:
    """Handles migration from backend auth to Clerk-only system"""
    
    def __init__(self):
        self.clerk_secret_key = os.getenv('CLERK_SECRET_KEY')
        if not self.clerk_secret_key:
            logger.warning("CLERK_SECRET_KEY not found. Using mock mode for development.")
            
    def get_existing_users(self) -> List[Dict[str, Any]]:
        """Extract all users from existing backend database"""
        if not os.path.exists(AUTH_DB):
            logger.error(f"Auth database {AUTH_DB} not found")
            return []
            
        conn = sqlite3.connect(AUTH_DB)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    id, email, first_name, last_name, username,
                    role, status, organization_id, 
                    is_email_verified, created_at, last_login,
                    preferred_language, timezone, profile_picture_url
                FROM users 
                ORDER BY created_at
            """)
            
            users = []
            for row in cursor.fetchall():
                user = dict(row)
                users.append(user)
                
            logger.info(f"Found {len(users)} users in backend database")
            return users
            
        except Exception as e:
            logger.error(f"Error reading users: {e}")
            return []
        finally:
            conn.close()
    
    def create_clerk_migration_data(self, users: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convert backend users to Clerk format"""
        clerk_users = []
        
        for user in users:
            # Map backend roles to Clerk metadata
            clerk_user = {
                "email_address": user['email'],
                "first_name": user['first_name'] or "User",
                "last_name": user['last_name'] or "Name",
                "username": user['username'] or user['email'].split('@')[0],
                "public_metadata": {
                    "role": user['role'] or "general_user",
                    "is_approved": user['status'] == 'approved',
                    "organization_id": user['organization_id'],
                    "migrated_from_backend": True,
                    "backend_user_id": user['id'],
                    "preferred_language": user['preferred_language'] or "en",
                    "timezone": user['timezone'] or "UTC",
                    "migration_date": datetime.utcnow().isoformat()
                },
                "private_metadata": {
                    "backend_created_at": user['created_at'],
                    "last_backend_login": user['last_login']
                }
            }
            
            # Add profile picture if exists
            if user['profile_picture_url']:
                clerk_user["profile_image_url"] = user['profile_picture_url']
            
            clerk_users.append(clerk_user)
            
        logger.info(f"Prepared {len(clerk_users)} users for Clerk migration")
        return clerk_users
    
    def save_migration_data(self, clerk_users: List[Dict[str, Any]]) -> str:
        """Save migration data to JSON file for manual import"""
        filename = f"clerk_migration_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        migration_data = {
            "migration_info": {
                "source": "KarigorAI Backend Auth",
                "total_users": len(clerk_users),
                "migration_date": datetime.utcnow().isoformat(),
                "clerk_project": "KarigorAI"
            },
            "users": clerk_users
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(migration_data, f, indent=2, ensure_ascii=False)
            
        logger.info(f"Migration data saved to {filename}")
        return filename
    
    def create_simplified_auth_middleware(self) -> str:
        """Create new simplified authentication middleware for Clerk-only"""
        
        simplified_middleware = '''"""
Simplified Clerk-Only Authentication Middleware for KarigorAI

This replaces the complex dual authentication system with a simple
Clerk JWT validation approach.
"""

import logging
from typing import Optional, Dict, Any
from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os
import json

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)

class ClerkAuthService:
    """Simplified Clerk authentication service"""
    
    @staticmethod
    def validate_clerk_token(token: str) -> Optional[Dict[str, Any]]:
        """Validate Clerk JWT token and extract user info"""
        try:
            if not token:
                return None
                
            # For development: Accept mock tokens
            if token.startswith('clerk_'):
                parts = token.split('_')
                if len(parts) >= 2:
                    username = parts[1] if len(parts) > 1 else 'user'
                    role = 'super_admin' if 'admin' in username else 'general_user'
                    
                    return {
                        'id': f"clerk_{username}",
                        'email': f"{username}@clerk.user",
                        'first_name': username.title(),
                        'last_name': 'User',
                        'role': role,
                        'is_approved': True,
                        'is_active': True,
                        'auth_type': 'clerk'
                    }
            
            # TODO: Implement proper JWT validation with Clerk public key
            # For now, decode without verification for development
            try:
                payload = jwt.decode(token, options={"verify_signature": False})
                
                # Extract user info from Clerk JWT
                user_id = payload.get('sub', 'unknown')
                email = payload.get('email', f"{user_id}@clerk.user")
                
                # Get metadata
                metadata = payload.get('public_metadata', {})
                role = metadata.get('role', 'general_user')
                is_approved = metadata.get('is_approved', False)
                
                return {
                    'id': user_id,
                    'email': email,
                    'first_name': payload.get('given_name', 'User'),
                    'last_name': payload.get('family_name', 'Name'),
                    'role': role,
                    'is_approved': is_approved,
                    'is_active': True,
                    'auth_type': 'clerk',
                    'organization_id': metadata.get('organization_id')
                }
                
            except Exception as e:
                logger.error(f"JWT decode error: {e}")
                return None
                
        except Exception as e:
            logger.error(f"Clerk token validation failed: {e}")
            return None

async def get_current_user(request: Request) -> Optional[Dict[str, Any]]:
    """Get current user from Clerk token"""
    # Extract token from Authorization header
    authorization = request.headers.get("Authorization")
    if not authorization or not authorization.startswith("Bearer "):
        return None
        
    token = authorization.split(" ")[1]
    return ClerkAuthService.validate_clerk_token(token)

async def get_current_user_required(request: Request) -> Dict[str, Any]:
    """Get current user (required - raises exception if not authenticated)"""
    user = await get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user

def require_role(required_role: str):
    """Decorator to require specific role"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
                    
            if not request:
                raise HTTPException(status_code=500, detail="Request not found")
                
            user = await get_current_user_required(request)
            
            # Role hierarchy: general_user < organization_user < super_admin
            role_hierarchy = {
                'general_user': 1,
                'organization_user': 2, 
                'super_admin': 3
            }
            
            user_level = role_hierarchy.get(user.get('role', 'general_user'), 1)
            required_level = role_hierarchy.get(required_role, 1)
            
            if user_level < required_level:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
                
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_approval(func):
    """Decorator to require user approval"""
    async def wrapper(*args, **kwargs):
        request = None
        for arg in args:
            if isinstance(arg, Request):
                request = arg
                break
                
        if not request:
            raise HTTPException(status_code=500, detail="Request not found")
            
        user = await get_current_user_required(request)
        
        if not user.get('is_approved', False):
            raise HTTPException(
                status_code=403, 
                detail="Account pending approval. Contact administrator."
            )
            
        return await func(*args, **kwargs)
    return wrapper
'''

        filename = "clerk_only_auth_middleware.py"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(simplified_middleware)
            
        logger.info(f"Created simplified auth middleware: {filename}")
        return filename
    
    def create_admin_approval_script(self) -> str:
        """Create script for admin to approve users via Clerk API"""
        
        admin_script = '''#!/usr/bin/env python3
"""
Clerk User Approval Script for KarigorAI

This script allows admins to approve/reject users via Clerk API.

Usage:
    python clerk_admin.py --list-pending        # List pending users
    python clerk_admin.py --approve <user_id>   # Approve user
    python clerk_admin.py --reject <user_id>    # Reject user
"""

import os
import requests
import json
import argparse
from typing import List, Dict, Any

class ClerkAdmin:
    """Admin operations for Clerk users"""
    
    def __init__(self):
        self.secret_key = os.getenv('CLERK_SECRET_KEY')
        if not self.secret_key:
            raise ValueError("CLERK_SECRET_KEY environment variable required")
            
        self.api_base = "https://api.clerk.dev/v1"
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json"
        }
    
    def list_pending_users(self) -> List[Dict[str, Any]]:
        """List users pending approval"""
        response = requests.get(
            f"{self.api_base}/users",
            headers=self.headers
        )
        
        if response.status_code != 200:
            print(f"Error fetching users: {response.text}")
            return []
            
        users = response.json()
        pending_users = []
        
        for user in users:
            metadata = user.get('public_metadata', {})
            if not metadata.get('is_approved', False):
                pending_users.append(user)
                
        return pending_users
    
    def approve_user(self, user_id: str) -> bool:
        """Approve a user"""
        response = requests.patch(
            f"{self.api_base}/users/{user_id}/metadata",
            headers=self.headers,
            json={
                "public_metadata": {
                    "is_approved": True,
                    "approved_at": "2025-01-01T00:00:00.000Z"  # Current timestamp
                }
            }
        )
        
        return response.status_code == 200
    
    def reject_user(self, user_id: str, reason: str = "") -> bool:
        """Reject a user"""
        response = requests.patch(
            f"{self.api_base}/users/{user_id}/metadata",
            headers=self.headers,
            json={
                "public_metadata": {
                    "is_approved": False,
                    "rejection_reason": reason,
                    "rejected_at": "2025-01-01T00:00:00.000Z"  # Current timestamp
                }
            }
        )
        
        return response.status_code == 200

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clerk User Admin")
    parser.add_argument("--list-pending", action="store_true", help="List pending users")
    parser.add_argument("--approve", help="Approve user by ID")
    parser.add_argument("--reject", help="Reject user by ID")
    parser.add_argument("--reason", help="Rejection reason")
    
    args = parser.parse_args()
    
    try:
        admin = ClerkAdmin()
        
        if args.list_pending:
            users = admin.list_pending_users()
            print(f"\\n📋 Found {len(users)} pending users:")
            for user in users:
                print(f"  ID: {user['id']}")
                print(f"  Email: {user['email_addresses'][0]['email_address']}")
                print(f"  Name: {user['first_name']} {user['last_name']}")
                print(f"  Created: {user['created_at']}")
                print("  ---")
                
        elif args.approve:
            if admin.approve_user(args.approve):
                print(f"✅ User {args.approve} approved successfully")
            else:
                print(f"❌ Failed to approve user {args.approve}")
                
        elif args.reject:
            reason = args.reason or "No reason provided"
            if admin.reject_user(args.reject, reason):
                print(f"❌ User {args.reject} rejected: {reason}")
            else:
                print(f"❌ Failed to reject user {args.reject}")
                
        else:
            parser.print_help()
            
    except Exception as e:
        print(f"Error: {e}")
'''

        filename = "clerk_admin.py"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(admin_script)
        
        # Make executable
        os.chmod(filename, 0o755)
        
        logger.info(f"Created admin script: {filename}")
        return filename
    
    def backup_existing_auth(self) -> str:
        """Backup existing authentication files"""
        import shutil
        import tarfile
        from datetime import datetime
        
        backup_name = f"auth_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
        
        files_to_backup = [
            'auth.db',
            'karigorai_auth.db', 
            'auth_middleware.py',
            'auth_models.py',
            'auth_routes.py',
            'clerk_auth_middleware.py'  # The problematic one we're replacing
        ]
        
        with tarfile.open(backup_name, 'w:gz') as tar:
            for file_path in files_to_backup:
                if os.path.exists(file_path):
                    tar.add(file_path)
                    logger.info(f"Backed up: {file_path}")
        
        logger.info(f"Authentication backup created: {backup_name}")
        return backup_name
    
    def cleanup_old_auth_files(self) -> List[str]:
        """Remove old authentication files after migration"""
        files_to_remove = [
            'auth_middleware.py',
            'auth_models.py', 
            'auth_routes.py',
            'clerk_auth_middleware.py',  # Replace with simplified version
            'init_auth.py',
            'verify_user_email.py'
        ]
        
        removed_files = []
        for file_path in files_to_remove:
            if os.path.exists(file_path):
                os.remove(file_path)
                removed_files.append(file_path)
                logger.info(f"Removed: {file_path}")
        
        return removed_files

def main():
    parser = argparse.ArgumentParser(description="Migrate KarigorAI to Clerk-only authentication")
    parser.add_argument("--dry-run", action="store_true", help="Preview migration without making changes")
    parser.add_argument("--execute", action="store_true", help="Execute the migration")
    parser.add_argument("--cleanup", action="store_true", help="Clean up old auth files")
    
    args = parser.parse_args()
    
    migration = ClerkMigration()
    
    if args.dry_run:
        logger.info("🔍 DRY RUN MODE - Previewing migration...")
        users = migration.get_existing_users()
        clerk_data = migration.create_clerk_migration_data(users)
        
        print(f"\\n📊 Migration Preview:")
        print(f"  - Backend users found: {len(users)}")
        print(f"  - Users to migrate to Clerk: {len(clerk_data)}")
        print(f"\\n👥 User Summary:")
        
        for user in clerk_data[:5]:  # Show first 5 users
            meta = user['public_metadata']
            print(f"  - {user['email_address']} ({meta['role']}) - {'✅ Approved' if meta['is_approved'] else '⏳ Pending'}")
            
        if len(clerk_data) > 5:
            print(f"  ... and {len(clerk_data) - 5} more users")
            
        print(f"\\n📋 Next Steps:")
        print(f"  1. Run with --execute to create migration files")
        print(f"  2. Import users to Clerk via their dashboard or API")
        print(f"  3. Update your application to use simplified auth")
        print(f"  4. Run with --cleanup to remove old auth files")
        
    elif args.execute:
        logger.info("🚀 Executing migration...")
        
        # Step 1: Backup existing files
        backup_file = migration.backup_existing_auth()
        print(f"✅ Created backup: {backup_file}")
        
        # Step 2: Export user data
        users = migration.get_existing_users()
        clerk_data = migration.create_clerk_migration_data(users)
        migration_file = migration.save_migration_data(clerk_data)
        print(f"✅ Migration data saved: {migration_file}")
        
        # Step 3: Create simplified auth middleware
        auth_file = migration.create_simplified_auth_middleware()
        print(f"✅ Created simplified auth: {auth_file}")
        
        # Step 4: Create admin tools
        admin_file = migration.create_admin_approval_script()
        print(f"✅ Created admin tools: {admin_file}")
        
        print(f"\\n🎉 Migration preparation complete!")
        print(f"\\n📋 Manual Steps Required:")
        print(f"  1. Import {migration_file} to Clerk:")
        print(f"     - Go to Clerk Dashboard > Users")  
        print(f"     - Use bulk import or API to create users")
        print(f"  2. Update api_server.py to use {auth_file}")
        print(f"  3. Set CLERK_SECRET_KEY environment variable")
        print(f"  4. Test authentication flow")
        print(f"  5. Run --cleanup when satisfied")
        
    elif args.cleanup:
        logger.info("🧹 Cleaning up old authentication files...")
        
        migration = ClerkMigration()
        removed_files = migration.cleanup_old_auth_files()
        
        print(f"\\n✅ Cleanup complete!")
        print(f"Removed {len(removed_files)} files:")
        for file_path in removed_files:
            print(f"  - {file_path}")
            
        print(f"\\n🎯 Your app now uses Clerk-only authentication!")
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()