import React from 'react'
import { screen } from '@testing-library/react'
import {
  PermissionGate,
  RoleGate,
  RoleSwitch,
  usePermission,
  useAnyPermission,
  useAllPermissions,
  PERMISSIONS,
  getUserPermissions,
  canUserPerform,
} from '@/components/RoleBasedAccess'
import {
  renderWithSuperAdmin,
  renderWithOrganizationUser,
  renderWithGeneralUser,
  renderWithUnauthenticated,
  mockUsers,
} from '../test-utils'

// Test component for hooks
function TestComponent({ permission }: { permission?: string }) {
  const hasPermission = usePermission(permission as any)
  const hasAnyPermission = useAnyPermission([PERMISSIONS.CHARACTER_CREATE, PERMISSIONS.STORY_GENERATE])
  const hasAllPermissions = useAllPermissions([PERMISSIONS.CHARACTER_VIEW, PERMISSIONS.STORY_GENERATE])
  
  return (
    <div>
      <div data-testid="has-permission">{hasPermission ? 'yes' : 'no'}</div>
      <div data-testid="has-any-permission">{hasAnyPermission ? 'yes' : 'no'}</div>
      <div data-testid="has-all-permissions">{hasAllPermissions ? 'yes' : 'no'}</div>
    </div>
  )
}

describe('RoleBasedAccess', () => {
  describe('PermissionGate', () => {
    it('shows content for users with permission', () => {
      renderWithSuperAdmin(
        <PermissionGate permission={PERMISSIONS.CHARACTER_CREATE}>
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      expect(screen.getByTestId('protected-content')).toBeInTheDocument()
    })

    it('hides content for users without permission', () => {
      renderWithGeneralUser(
        <PermissionGate permission={PERMISSIONS.CHARACTER_CREATE}>
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      expect(screen.queryByTestId('protected-content')).not.toBeInTheDocument()
    })

    it('shows fallback for users without permission', () => {
      renderWithGeneralUser(
        <PermissionGate 
          permission={PERMISSIONS.CHARACTER_CREATE}
          fallback={<div data-testid="fallback">No Access</div>}
        >
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      expect(screen.queryByTestId('protected-content')).not.toBeInTheDocument()
      expect(screen.getByTestId('fallback')).toBeInTheDocument()
    })

    it('works with multiple permissions (any)', () => {
      renderWithGeneralUser(
        <PermissionGate 
          permissions={[PERMISSIONS.CHARACTER_CREATE, PERMISSIONS.STORY_GENERATE]}
          requireAll={false}
        >
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      // General user has STORY_GENERATE permission
      expect(screen.getByTestId('protected-content')).toBeInTheDocument()
    })

    it('works with multiple permissions (all)', () => {
      renderWithGeneralUser(
        <PermissionGate 
          permissions={[PERMISSIONS.CHARACTER_CREATE, PERMISSIONS.STORY_GENERATE]}
          requireAll={true}
        >
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      // General user doesn't have CHARACTER_CREATE permission
      expect(screen.queryByTestId('protected-content')).not.toBeInTheDocument()
    })

    it('hides content for unauthenticated users', () => {
      renderWithUnauthenticated(
        <PermissionGate permission={PERMISSIONS.CHARACTER_VIEW}>
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      expect(screen.queryByTestId('protected-content')).not.toBeInTheDocument()
    })
  })

  describe('RoleGate', () => {
    it('shows content for users with correct role', () => {
      renderWithSuperAdmin(
        <RoleGate roles={['super_admin']}>
          <div data-testid="role-content">Admin Content</div>
        </RoleGate>
      )
      
      expect(screen.getByTestId('role-content')).toBeInTheDocument()
    })

    it('hides content for users with incorrect role', () => {
      renderWithGeneralUser(
        <RoleGate roles={['super_admin']}>
          <div data-testid="role-content">Admin Content</div>
        </RoleGate>
      )
      
      expect(screen.queryByTestId('role-content')).not.toBeInTheDocument()
    })

    it('works with multiple roles', () => {
      renderWithOrganizationUser(
        <RoleGate roles={['super_admin', 'organization_user']}>
          <div data-testid="role-content">Multi-Role Content</div>
        </RoleGate>
      )
      
      expect(screen.getByTestId('role-content')).toBeInTheDocument()
    })

    it('shows fallback for users without role', () => {
      renderWithGeneralUser(
        <RoleGate 
          roles={['super_admin']}
          fallback={<div data-testid="fallback">No Access</div>}
        >
          <div data-testid="role-content">Admin Content</div>
        </RoleGate>
      )
      
      expect(screen.queryByTestId('role-content')).not.toBeInTheDocument()
      expect(screen.getByTestId('fallback')).toBeInTheDocument()
    })
  })

  describe('RoleSwitch', () => {
    it('shows super admin content for super admin', () => {
      renderWithSuperAdmin(
        <RoleSwitch
          superAdmin={<div data-testid="super-admin">Super Admin Content</div>}
          organizationUser={<div data-testid="org-user">Org User Content</div>}
          generalUser={<div data-testid="general-user">General User Content</div>}
        />
      )
      
      expect(screen.getByTestId('super-admin')).toBeInTheDocument()
      expect(screen.queryByTestId('org-user')).not.toBeInTheDocument()
      expect(screen.queryByTestId('general-user')).not.toBeInTheDocument()
    })

    it('shows organization user content for organization user', () => {
      renderWithOrganizationUser(
        <RoleSwitch
          superAdmin={<div data-testid="super-admin">Super Admin Content</div>}
          organizationUser={<div data-testid="org-user">Org User Content</div>}
          generalUser={<div data-testid="general-user">General User Content</div>}
        />
      )
      
      expect(screen.queryByTestId('super-admin')).not.toBeInTheDocument()
      expect(screen.getByTestId('org-user')).toBeInTheDocument()
      expect(screen.queryByTestId('general-user')).not.toBeInTheDocument()
    })

    it('shows general user content for general user', () => {
      renderWithGeneralUser(
        <RoleSwitch
          superAdmin={<div data-testid="super-admin">Super Admin Content</div>}
          organizationUser={<div data-testid="org-user">Org User Content</div>}
          generalUser={<div data-testid="general-user">General User Content</div>}
        />
      )
      
      expect(screen.queryByTestId('super-admin')).not.toBeInTheDocument()
      expect(screen.queryByTestId('org-user')).not.toBeInTheDocument()
      expect(screen.getByTestId('general-user')).toBeInTheDocument()
    })

    it('shows unauthenticated content for unauthenticated users', () => {
      renderWithUnauthenticated(
        <RoleSwitch
          superAdmin={<div data-testid="super-admin">Super Admin Content</div>}
          unauthenticated={<div data-testid="unauthenticated">Please Login</div>}
        />
      )
      
      expect(screen.queryByTestId('super-admin')).not.toBeInTheDocument()
      expect(screen.getByTestId('unauthenticated')).toBeInTheDocument()
    })

    it('shows fallback when no role-specific content is provided', () => {
      renderWithGeneralUser(
        <RoleSwitch
          superAdmin={<div data-testid="super-admin">Super Admin Content</div>}
          fallback={<div data-testid="fallback">Default Content</div>}
        />
      )
      
      expect(screen.queryByTestId('super-admin')).not.toBeInTheDocument()
      expect(screen.getByTestId('fallback')).toBeInTheDocument()
    })
  })

  describe('Permission Hooks', () => {
    it('usePermission returns correct values for different roles', () => {
      // Super admin has CHARACTER_CREATE permission
      const { rerender } = renderWithSuperAdmin(
        <TestComponent permission={PERMISSIONS.CHARACTER_CREATE} />
      )
      expect(screen.getByTestId('has-permission')).toHaveTextContent('yes')

      // General user doesn't have CHARACTER_CREATE permission
      rerender(
        <TestComponent permission={PERMISSIONS.CHARACTER_CREATE} />
      )
      renderWithGeneralUser(
        <TestComponent permission={PERMISSIONS.CHARACTER_CREATE} />
      )
    })

    it('useAnyPermission works correctly', () => {
      // General user has STORY_GENERATE but not CHARACTER_CREATE
      renderWithGeneralUser(<TestComponent />)
      expect(screen.getByTestId('has-any-permission')).toHaveTextContent('yes')
    })

    it('useAllPermissions works correctly', () => {
      // General user has both CHARACTER_VIEW and STORY_GENERATE
      renderWithGeneralUser(<TestComponent />)
      expect(screen.getByTestId('has-all-permissions')).toHaveTextContent('yes')
    })
  })

  describe('Utility Functions', () => {
    it('getUserPermissions returns correct permissions for each role', () => {
      const superAdminPermissions = getUserPermissions(mockUsers.superAdmin)
      const generalUserPermissions = getUserPermissions(mockUsers.generalUser)
      
      expect(superAdminPermissions).toContain(PERMISSIONS.CHARACTER_CREATE)
      expect(superAdminPermissions).toContain(PERMISSIONS.SYSTEM_ADMIN)
      
      expect(generalUserPermissions).toContain(PERMISSIONS.CHARACTER_VIEW)
      expect(generalUserPermissions).toContain(PERMISSIONS.STORY_GENERATE)
      expect(generalUserPermissions).not.toContain(PERMISSIONS.CHARACTER_CREATE)
      expect(generalUserPermissions).not.toContain(PERMISSIONS.SYSTEM_ADMIN)
    })

    it('canUserPerform works correctly', () => {
      expect(canUserPerform(mockUsers.superAdmin, PERMISSIONS.CHARACTER_CREATE)).toBe(true)
      expect(canUserPerform(mockUsers.generalUser, PERMISSIONS.CHARACTER_CREATE)).toBe(false)
      expect(canUserPerform(mockUsers.generalUser, PERMISSIONS.STORY_GENERATE)).toBe(true)
      expect(canUserPerform(null, PERMISSIONS.CHARACTER_VIEW)).toBe(false)
    })
  })

  describe('Edge Cases', () => {
    it('handles null user gracefully', () => {
      renderWithUnauthenticated(
        <PermissionGate permission={PERMISSIONS.CHARACTER_VIEW}>
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      expect(screen.queryByTestId('protected-content')).not.toBeInTheDocument()
    })

    it('handles empty permissions array', () => {
      renderWithGeneralUser(
        <PermissionGate permissions={[]}>
          <div data-testid="protected-content">Protected Content</div>
        </PermissionGate>
      )
      
      // Should show content for authenticated users when no permissions specified
      expect(screen.getByTestId('protected-content')).toBeInTheDocument()
    })
  })
}) 