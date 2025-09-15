'use client'

// Clerk-only authentication utilities for KarigorAI
// This file replaces the legacy auth context with Clerk-only patterns

import { useUser, useAuth as useClerkAuth } from '@clerk/nextjs'

// Re-export Clerk hooks for consistency
export { useUser, useAuth } from '@clerk/nextjs'

// Helper function to check user role from Clerk publicMetadata
export function useUserRole() {
  const { user } = useUser()
  const role = user?.publicMetadata?.role as string
  return role || 'general_user'
}

// Helper function to check if user is approved
export function useUserApproval() {
  const { user } = useUser()
  const isApproved = user?.publicMetadata?.is_approved as boolean
  return isApproved || false
}

// Helper function to get auth token for API calls
export async function getAuthToken() {
  try {
    // This should be called from a client component with Clerk context
    if (typeof window === 'undefined') return null
    
    const { getToken } = useClerkAuth()
    return await getToken()
  } catch (error) {
    console.error('Error getting auth token:', error)
    return null
  }
}

// Helper function to make authenticated API calls
export async function makeAuthenticatedRequest(endpoint: string, options: RequestInit = {}) {
  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
  
  try {
    // Get token using Clerk's getToken method
    const { getToken } = useClerkAuth()
    const token = await getToken()
    
    const headers = {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
      ...options.headers,
    }

    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || `HTTP ${response.status}`)
    }

    return response.json()
  } catch (error) {
    console.error('API request failed:', error)
    throw error
  }
}