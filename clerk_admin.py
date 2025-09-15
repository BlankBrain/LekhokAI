#!/usr/bin/env python3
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
            print(f"\n📋 Found {len(users)} pending users:")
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
