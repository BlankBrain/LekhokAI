import React, { ReactNode } from 'react'
import { useClerkApi, KarigorUser } from '@/lib/clerk-utils'
import { useUser } from '@clerk/nextjs'

// Permission definitions based on the backend role system
export const PERMISSIONS = {
  // Character permissions
  CHARACTER_CREATE: 'character_create',
  CHARACTER_VIEW: 'character_view',
  CHARACTER_EDIT: 'character_edit',
  CHARACTER_DELETE: 'character_delete',
  
  // Story permissions
  STORY_GENERATE: 'story_generate',
  STORY_VIEW_OWN: 'story_view_own',
  STORY_VIEW_ALL: 'story_view_all',
  STORY_EDIT_OWN: 'story_edit_own',
  STORY_EDIT_ALL: 'story_edit_all',
  STORY_DELETE_OWN: 'story_delete_own',
  STORY_DELETE_ALL: 'story_delete_all',
  
  // System permissions
  SYSTEM_ADMIN: 'system_admin',
  SYSTEM_SETTINGS: 'system_settings',
  SYSTEM_ANALYTICS: 'system_analytics',
  
  // User management permissions
  USER_MANAGE: 'user_manage',
  USER_VIEW: 'user_view',
} as const

export type Permission = typeof PERMISSIONS[keyof typeof PERMISSIONS]

// Role-based permission mapping (matches backend auth_models.py)
const ROLE_PERMISSIONS: Record<KarigorUser['role'], Permission[]> = {
  super_admin: [
    // All permissions for super admin
    PERMISSIONS.CHARACTER_CREATE,
    PERMISSIONS.CHARACTER_VIEW,
    PERMISSIONS.CHARACTER_EDIT,
    PERMISSIONS.CHARACTER_DELETE,
    PERMISSIONS.STORY_GENERATE,
    PERMISSIONS.STORY_VIEW_OWN,
    PERMISSIONS.STORY_VIEW_ALL,
    PERMISSIONS.STORY_EDIT_OWN,
    PERMISSIONS.STORY_EDIT_ALL,
    PERMISSIONS.STORY_DELETE_OWN,
    PERMISSIONS.STORY_DELETE_ALL,
    PERMISSIONS.SYSTEM_ADMIN,
    PERMISSIONS.SYSTEM_SETTINGS,
    PERMISSIONS.SYSTEM_ANALYTICS,
    PERMISSIONS.USER_MANAGE,
    PERMISSIONS.USER_VIEW,
  ],
  organization_user: [
    // Organization users can view and create characters (within limits) and manage their own stories
    PERMISSIONS.CHARACTER_VIEW,
    PERMISSIONS.CHARACTER_CREATE,
    PERMISSIONS.CHARACTER_EDIT,
    PERMISSIONS.CHARACTER_DELETE,
    PERMISSIONS.STORY_GENERATE,
    PERMISSIONS.STORY_VIEW_OWN,
    PERMISSIONS.STORY_EDIT_OWN,
    PERMISSIONS.STORY_DELETE_OWN,
  ],
  general_user: [
    // General users can only view characters and manage their own stories
    PERMISSIONS.CHARACTER_VIEW,
    PERMISSIONS.STORY_GENERATE,
    PERMISSIONS.STORY_VIEW_OWN,
    PERMISSIONS.STORY_EDIT_OWN,
    PERMISSIONS.STORY_DELETE_OWN,
  ],
}

// Hook to check if user has specific permission
export function usePermission(permission: Permission): boolean {
  const { user, isAuthenticated } = useClerkApi()
  
  if (!isAuthenticated || !user) {
    return false
  }
  
  const userPermissions = ROLE_PERMISSIONS[user.role] || []
  return userPermissions.includes(permission)
}

// Hook to check if user has any of the specified permissions
export function useAnyPermission(permissions: Permission[]): boolean {
  const { user, isAuthenticated } = useClerkApi()
  
  if (!isAuthenticated || !user) {
    return false
  }
  
  const userPermissions = ROLE_PERMISSIONS[user.role] || []
  return permissions.some(permission => userPermissions.includes(permission))
}

// Hook to check if user has all of the specified permissions
export function useAllPermissions(permissions: Permission[]): boolean {
  const { user, isAuthenticated } = useClerkApi()
  
  if (!isAuthenticated || !user) {
    return false
  }
  
  const userPermissions = ROLE_PERMISSIONS[user.role] || []
  return permissions.every(permission => userPermissions.includes(permission))
}

// Component to conditionally render content based on permissions
interface PermissionGateProps {
  permission?: Permission
  permissions?: Permission[]
  requireAll?: boolean // If true, user must have ALL permissions; if false, user needs ANY permission
  fallback?: ReactNode
  children: ReactNode
}

export function PermissionGate({ 
  permission, 
  permissions = [], 
  requireAll = false, 
  fallback = null, 
  children 
}: PermissionGateProps) {
  const { user, isAuthenticated } = useClerkApi()
  
  // If not authenticated, don't show content
  if (!isAuthenticated || !user) {
    return <>{fallback}</>
  }
  
  const userPermissions = ROLE_PERMISSIONS[user.role] || []
  
  let hasAccess = false
  
  if (permission) {
    // Single permission check
    hasAccess = userPermissions.includes(permission)
  } else if (permissions.length > 0) {
    // Multiple permissions check
    if (requireAll) {
      hasAccess = permissions.every(perm => userPermissions.includes(perm))
    } else {
      hasAccess = permissions.some(perm => userPermissions.includes(perm))
    }
  } else {
    // No permissions specified, allow access for authenticated users
    hasAccess = true
  }
  
  return hasAccess ? <>{children}</> : <>{fallback}</>
}

// Component to conditionally render content based on user role
interface RoleGateProps {
  roles: KarigorUser['role'][]
  fallback?: ReactNode
  children: ReactNode
}

export function RoleGate({ roles, fallback = null, children }: RoleGateProps) {
  const { user, isAuthenticated } = useClerkApi()
  
  if (!isAuthenticated || !user || !roles.includes(user.role)) {
    return <>{fallback}</>
  }
  
  return <>{children}</>
}

// Component to show different content based on user role
interface RoleSwitchProps {
  superAdmin?: ReactNode
  organizationUser?: ReactNode
  generalUser?: ReactNode
  unauthenticated?: ReactNode
  fallback?: ReactNode
}

export function RoleSwitch({ 
  superAdmin, 
  organizationUser, 
  generalUser, 
  unauthenticated, 
  fallback = null 
}: RoleSwitchProps) {
  const { user, isAuthenticated } = useClerkApi()
  
  if (!isAuthenticated || !user) {
    return <>{unauthenticated || fallback}</>
  }
  
  switch (user.role) {
    case 'super_admin':
      return <>{superAdmin || fallback}</>
    case 'organization_user':
      return <>{organizationUser || fallback}</>
    case 'general_user':
      return <>{generalUser || fallback}</>
    default:
      return <>{fallback}</>
  }
}

// Higher-order component for protecting entire components
export function withPermission<P extends object>(
  Component: React.ComponentType<P>,
  permission: Permission,
  fallback?: ReactNode
) {
  return function PermissionProtectedComponent(props: P) {
    return (
      <PermissionGate permission={permission} fallback={fallback}>
        <Component {...props} />
      </PermissionGate>
    )
  }
}

// Higher-order component for protecting components by role
export function withRole<P extends object>(
  Component: React.ComponentType<P>,
  roles: KarigorUser['role'][],
  fallback?: ReactNode
) {
  return function RoleProtectedComponent(props: P) {
    return (
      <RoleGate roles={roles} fallback={fallback}>
        <Component {...props} />
      </RoleGate>
    )
  }
}

// Utility function to get user's permissions (useful for debugging)
export function getUserPermissions(user: KarigorUser | null): Permission[] {
  if (!user) return []
  return ROLE_PERMISSIONS[user.role] || []
}

// Utility function to check if user can perform action
export function canUserPerform(user: KarigorUser | null, permission: Permission): boolean {
  if (!user) return false
  const userPermissions = ROLE_PERMISSIONS[user.role] || []
  return userPermissions.includes(permission)
}