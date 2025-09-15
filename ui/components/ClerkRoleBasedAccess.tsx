'use client'

import React, { ReactNode } from 'react'
import { useUser } from '@clerk/nextjs'

interface ClerkRoleBasedAccessProps {
  children: ReactNode
  allowedRoles?: ('general_user' | 'organization_user' | 'super_admin')[]
  requiredRole?: 'general_user' | 'organization_user' | 'super_admin'
  requireApproval?: boolean
  fallback?: ReactNode
  hideFromRole?: ('general_user' | 'organization_user' | 'super_admin')[]
}

// Role hierarchy: super_admin > organization_user > general_user
const roleHierarchy = {
  general_user: 1,
  organization_user: 2,
  super_admin: 3
}

function hasRequiredRole(userRole: string, requiredRole: string): boolean {
  const userLevel = roleHierarchy[userRole as keyof typeof roleHierarchy] || 0
  const requiredLevel = roleHierarchy[requiredRole as keyof typeof roleHierarchy] || 0
  return userLevel >= requiredLevel
}

export function ClerkRoleBasedAccess({
  children,
  allowedRoles,
  requiredRole,
  requireApproval = false,
  fallback = null,
  hideFromRole = []
}: ClerkRoleBasedAccessProps) {
  const { user, isLoaded } = useUser()

  // Don't render anything while Clerk is loading
  if (!isLoaded) {
    return null
  }

  // If user is not signed in, don't render
  if (!user) {
    return <>{fallback}</>
  }

  // Get user role and approval status from Clerk metadata
  const userRole = user?.publicMetadata?.role as string || 'general_user'
  const isApproved = user?.publicMetadata?.is_approved as boolean ?? false

  // Hide from specific roles
  if (hideFromRole.includes(userRole as any)) {
    return <>{fallback}</>
  }

  // Check if user's role is explicitly allowed
  if (allowedRoles && !allowedRoles.includes(userRole as any)) {
    return <>{fallback}</>
  }

  // Check role hierarchy requirements
  if (requiredRole && !hasRequiredRole(userRole, requiredRole)) {
    return <>{fallback}</>
  }

  // Check approval requirements (super_admin bypasses approval)
  if (requireApproval && !isApproved && userRole !== 'super_admin') {
    return <>{fallback}</>
  }

  // User meets all requirements, render children
  return <>{children}</>
}

// Higher-order component version
export function withClerkRoleAccess<P extends object>(
  Component: React.ComponentType<P>,
  accessConfig: Omit<ClerkRoleBasedAccessProps, 'children' | 'fallback'>
) {
  return function ClerkRoleProtectedComponent(props: P) {
    return (
      <ClerkRoleBasedAccess {...accessConfig}>
        <Component {...props} />
      </ClerkRoleBasedAccess>
    )
  }
}

// Utility hook to get current user role and permissions
export function useClerkRole() {
  const { user, isLoaded } = useUser()

  if (!isLoaded || !user) {
    return {
      role: null,
      isApproved: false,
      isActive: false,
      hasRole: () => false,
      hasMinimumRole: () => false,
      isLoaded
    }
  }

  const role = user.publicMetadata?.role as string || 'general_user'
  const isApproved = user.publicMetadata?.is_approved as boolean ?? false
  const isActive = user.publicMetadata?.is_active as boolean ?? true

  return {
    role,
    isApproved,
    isActive,
    hasRole: (targetRole: string) => role === targetRole,
    hasMinimumRole: (minimumRole: string) => hasRequiredRole(role, minimumRole),
    isLoaded
  }
}