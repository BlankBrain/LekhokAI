'use client'

import { useAuth, useUser } from '@clerk/nextjs'
import { useCallback, useMemo } from 'react'

// API Base URL
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Types matching the existing User interface
export interface KarigorUser {
  id: number | string
  email: string
  first_name: string
  last_name: string
  username?: string
  full_name?: string
  role: 'general_user' | 'organization_user' | 'super_admin'
  organization_id?: number
  organization_name?: string
  status: string
  is_email_verified: boolean
  is_active: boolean
  is_approved: boolean
  created_at?: string
  last_login?: string
  auth_provider?: string
  preferred_language?: string
  timezone?: string
  profile_picture?: string
  preferences?: Record<string, any>
}

// Convert Clerk user to KarigorUser format
export function clerkUserToKarigorUser(clerkUser: any): KarigorUser | null {
  if (!clerkUser) return null

  return {
    id: clerkUser.id,
    email: clerkUser.emailAddresses?.[0]?.emailAddress || '',
    first_name: clerkUser.firstName || '',
    last_name: clerkUser.lastName || '',
    username: clerkUser.username || '',
    full_name: clerkUser.fullName || `${clerkUser.firstName || ''} ${clerkUser.lastName || ''}`.trim(),
    role: (clerkUser.publicMetadata?.role as any) || 'general_user',
    organization_id: clerkUser.publicMetadata?.organization_id as number,
    organization_name: clerkUser.publicMetadata?.organization_name as string,
    status: clerkUser.publicMetadata?.status as string || 'active',
    is_email_verified: clerkUser.emailAddresses?.[0]?.verification?.status === 'verified' || false,
    is_active: (clerkUser.publicMetadata?.is_active as boolean) ?? true,
    is_approved: (clerkUser.publicMetadata?.is_approved as boolean) ?? false,
    created_at: clerkUser.createdAt ? new Date(clerkUser.createdAt).toISOString() : undefined,
    last_login: clerkUser.lastSignInAt ? new Date(clerkUser.lastSignInAt).toISOString() : undefined,
    auth_provider: 'clerk',
    preferred_language: clerkUser.publicMetadata?.preferred_language as string,
    timezone: clerkUser.publicMetadata?.timezone as string,
    profile_picture: clerkUser.imageUrl || '',
    preferences: clerkUser.publicMetadata?.preferences as Record<string, any>
  }
}

// Hook for making authenticated API calls with Clerk
export function useClerkApi() {
  const { getToken } = useAuth()
  const { user } = useUser()

  const apiCall = useCallback(async (endpoint: string, options: RequestInit = {}) => {
    try {
      // Get Clerk session token
      const token = await getToken()
      console.log('🔐 Authentication Debug:', {
        endpoint,
        hasToken: !!token,
        tokenType: token ? typeof token : 'null',
        tokenLength: token ? token.length : 0,
        tokenStart: token ? token.substring(0, 20) + '...' : 'no token',
        user: !!user,
        userId: user?.id || 'no user'
      })
      
      // Development mode fallback - generate mock token if no real token
      let finalToken = token
      if (!token && process.env.NODE_ENV === 'development') {
        // Generate development mock token with normalized user ID
        let mockUserId = 'testuser'
        
        if (user?.id) {
          // Extract clean user ID from Clerk
          mockUserId = user.id.replace(/[^a-zA-Z0-9]/g, '').toLowerCase()
        } else if (user?.email) {
          // Use email prefix as user ID
          mockUserId = user.email.split('@')[0].replace(/[^a-zA-Z0-9]/g, '').toLowerCase()
        }
        
        finalToken = `clerk_${mockUserId}`
        console.log('🔧 Development mode: Generated mock token for user:', mockUserId)
        console.log('🔧 Mock token:', finalToken)
      }
      
      const headers = {
        'Content-Type': 'application/json',
        ...(finalToken && { 
          'Authorization': `Bearer ${finalToken}`,
          'X-Clerk-Token': finalToken 
        }),
        ...options.headers,
      }

      console.log('📡 API Request:', {
        url: `${API_BASE}${endpoint}`,
        method: options.method || 'GET',
        hasAuth: !!finalToken
      })

      const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
        credentials: 'include',
      })

      console.log('📨 API Response:', {
        status: response.status,
        statusText: response.statusText,
        ok: response.ok
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        console.error('❌ API Error Details:', {
          status: response.status,
          errorData,
          endpoint,
          hasToken: !!finalToken
        })
        throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`)
      }

      return response.json()
    } catch (error) {
      console.error('💥 API call failed:', {
        error: error.message,
        endpoint,
        hasUser: !!user
      })
      throw error
    }
  }, [getToken, user])

  // Memoize the user transformation to prevent unnecessary recalculations
  const karigorUser = useMemo(() => {
    return user ? clerkUserToKarigorUser(user) : null
  }, [user])

  const getUserHeaders = useCallback(async () => {
    const token = await getToken()
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
      'X-Clerk-Token': token || ''
    }
  }, [getToken])

  return {
    apiCall,
    getUserHeaders,
    user: karigorUser,
    isAuthenticated: !!user,
    clerkUser: user
  }
}

// Utility functions for role checking
export const roleHierarchy = {
  general_user: 1,
  organization_user: 2,
  super_admin: 3
}

export function hasRequiredRole(userRole: string, requiredRole: string): boolean {
  const userLevel = roleHierarchy[userRole as keyof typeof roleHierarchy] || 0
  const requiredLevel = roleHierarchy[requiredRole as keyof typeof roleHierarchy] || 0
  return userLevel >= requiredLevel
}

export function isRoleAllowed(userRole: string, allowedRoles: string[]): boolean {
  return allowedRoles.includes(userRole)
}

// Helper to get auth headers without hooks (for use in server actions or outside components)
export async function getClerkAuthHeaders(getToken: () => Promise<string | null>) {
  const token = await getToken()
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`,
    'X-Clerk-Token': token || ''
  }
}

// Migration helper functions
export function isLegacyAuth(): boolean {
  // Check if old session token exists
  return typeof window !== 'undefined' && !!localStorage.getItem('session_token')
}

export function clearLegacyAuth(): void {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('session_token')
  }
}

// Error handling utilities
export class ClerkApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
    public endpoint: string
  ) {
    super(`API Error ${status}: ${detail}`)
    this.name = 'ClerkApiError'
  }
}

export function handleApiError(error: any, endpoint: string): never {
  if (error instanceof Response) {
    throw new ClerkApiError(
      error.status,
      error.statusText || 'Unknown error',
      endpoint
    )
  }
  
  if (error instanceof Error) {
    throw error
  }
  
  throw new Error(`Unknown error calling ${endpoint}`)
}