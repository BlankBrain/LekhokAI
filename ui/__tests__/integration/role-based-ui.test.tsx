import { getUserPermissions, canUserPerform, PERMISSIONS } from '@/components/RoleBasedAccess'

// Mock user data for testing
const mockSuperAdmin = {
  id: 1,
  email: 'admin@example.com',
  first_name: 'Super',
  last_name: 'Admin',
  username: 'superadmin',
  full_name: 'Super Admin',
  role: 'super_admin' as const,
  status: 'active',
  is_email_verified: true,
  is_active: true,
  is_approved: true,
  created_at: '2024-01-01T00:00:00Z',
}

const mockGeneralUser = {
  id: 3,
  email: 'user@example.com',
  first_name: 'General',
  last_name: 'User',
  username: 'generaluser',
  full_name: 'General User',
  role: 'general_user' as const,
  status: 'active',
  is_email_verified: true,
  is_active: true,
  is_approved: true,
  created_at: '2024-01-01T00:00:00Z',
}

describe('Role-Based UI Integration', () => {
  describe('Permission System', () => {
    it('super admin has all permissions', () => {
      const permissions = getUserPermissions(mockSuperAdmin)
      
      // Super admin should have character permissions
      expect(permissions).toContain(PERMISSIONS.CHARACTER_CREATE)
      expect(permissions).toContain(PERMISSIONS.CHARACTER_VIEW)
      expect(permissions).toContain(PERMISSIONS.CHARACTER_EDIT)
      expect(permissions).toContain(PERMISSIONS.CHARACTER_DELETE)
      
      // Super admin should have system permissions
      expect(permissions).toContain(PERMISSIONS.SYSTEM_ADMIN)
      expect(permissions).toContain(PERMISSIONS.SYSTEM_SETTINGS)
      
      // Super admin should have story permissions
      expect(permissions).toContain(PERMISSIONS.STORY_GENERATE)
      expect(permissions).toContain(PERMISSIONS.STORY_VIEW_ALL)
      expect(permissions).toContain(PERMISSIONS.STORY_EDIT_ALL)
      expect(permissions).toContain(PERMISSIONS.STORY_DELETE_ALL)
    })

    it('general user has limited permissions', () => {
      const permissions = getUserPermissions(mockGeneralUser)
      
      // General user should have basic permissions
      expect(permissions).toContain(PERMISSIONS.CHARACTER_VIEW)
      expect(permissions).toContain(PERMISSIONS.STORY_GENERATE)
      expect(permissions).toContain(PERMISSIONS.STORY_VIEW_OWN)
      expect(permissions).toContain(PERMISSIONS.STORY_EDIT_OWN)
      expect(permissions).toContain(PERMISSIONS.STORY_DELETE_OWN)
      
      // General user should NOT have admin permissions
      expect(permissions).not.toContain(PERMISSIONS.CHARACTER_CREATE)
      expect(permissions).not.toContain(PERMISSIONS.CHARACTER_EDIT)
      expect(permissions).not.toContain(PERMISSIONS.CHARACTER_DELETE)
      expect(permissions).not.toContain(PERMISSIONS.SYSTEM_ADMIN)
      expect(permissions).not.toContain(PERMISSIONS.SYSTEM_SETTINGS)
      expect(permissions).not.toContain(PERMISSIONS.STORY_VIEW_ALL)
      expect(permissions).not.toContain(PERMISSIONS.STORY_EDIT_ALL)
      expect(permissions).not.toContain(PERMISSIONS.STORY_DELETE_ALL)
    })

    it('canUserPerform works correctly for different roles', () => {
      // Super admin can perform admin actions
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.CHARACTER_CREATE)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.SYSTEM_ADMIN)).toBe(true)
      
      // General user cannot perform admin actions
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_CREATE)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.SYSTEM_ADMIN)).toBe(false)
      
      // General user can perform basic actions
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_VIEW)).toBe(true)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_GENERATE)).toBe(true)
      
      // Null user cannot perform any actions
      expect(canUserPerform(null, PERMISSIONS.CHARACTER_VIEW)).toBe(false)
      expect(canUserPerform(null, PERMISSIONS.STORY_GENERATE)).toBe(false)
    })
  })

  describe('Permission Constants', () => {
    it('has all required character permissions', () => {
      expect(PERMISSIONS.CHARACTER_CREATE).toBe('character_create')
      expect(PERMISSIONS.CHARACTER_VIEW).toBe('character_view')
      expect(PERMISSIONS.CHARACTER_EDIT).toBe('character_edit')
      expect(PERMISSIONS.CHARACTER_DELETE).toBe('character_delete')
    })

    it('has all required story permissions', () => {
      expect(PERMISSIONS.STORY_GENERATE).toBe('story_generate')
      expect(PERMISSIONS.STORY_VIEW_OWN).toBe('story_view_own')
      expect(PERMISSIONS.STORY_VIEW_ALL).toBe('story_view_all')
      expect(PERMISSIONS.STORY_EDIT_OWN).toBe('story_edit_own')
      expect(PERMISSIONS.STORY_EDIT_ALL).toBe('story_edit_all')
      expect(PERMISSIONS.STORY_DELETE_OWN).toBe('story_delete_own')
      expect(PERMISSIONS.STORY_DELETE_ALL).toBe('story_delete_all')
    })

    it('has all required system permissions', () => {
      expect(PERMISSIONS.SYSTEM_ADMIN).toBe('system_admin')
      expect(PERMISSIONS.SYSTEM_SETTINGS).toBe('system_settings')
      expect(PERMISSIONS.SYSTEM_ANALYTICS).toBe('system_analytics')
    })
  })

  describe('Role Hierarchy', () => {
    it('maintains proper permission hierarchy', () => {
      const superAdminPerms = getUserPermissions(mockSuperAdmin)
      const generalUserPerms = getUserPermissions(mockGeneralUser)
      
      // Super admin should have more permissions than general user
      expect(superAdminPerms.length).toBeGreaterThan(generalUserPerms.length)
      
      // All general user permissions should be included in super admin permissions
      generalUserPerms.forEach(permission => {
        expect(superAdminPerms).toContain(permission)
      })
    })

    it('enforces character management restrictions', () => {
      // Only super admin can create/edit/delete characters
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.CHARACTER_CREATE)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.CHARACTER_EDIT)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.CHARACTER_DELETE)).toBe(true)
      
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_CREATE)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_EDIT)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_DELETE)).toBe(false)
      
      // But both can view characters
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.CHARACTER_VIEW)).toBe(true)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.CHARACTER_VIEW)).toBe(true)
    })

    it('enforces story management restrictions', () => {
      // Both can generate stories
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.STORY_GENERATE)).toBe(true)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_GENERATE)).toBe(true)
      
      // General user can only manage own stories
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_VIEW_OWN)).toBe(true)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_EDIT_OWN)).toBe(true)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_DELETE_OWN)).toBe(true)
      
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_VIEW_ALL)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_EDIT_ALL)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.STORY_DELETE_ALL)).toBe(false)
      
      // Super admin can manage all stories
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.STORY_VIEW_ALL)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.STORY_EDIT_ALL)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.STORY_DELETE_ALL)).toBe(true)
    })

    it('enforces system administration restrictions', () => {
      // Only super admin can access system features
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.SYSTEM_ADMIN)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.SYSTEM_SETTINGS)).toBe(true)
      expect(canUserPerform(mockSuperAdmin, PERMISSIONS.SYSTEM_ANALYTICS)).toBe(true)
      
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.SYSTEM_ADMIN)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.SYSTEM_SETTINGS)).toBe(false)
      expect(canUserPerform(mockGeneralUser, PERMISSIONS.SYSTEM_ANALYTICS)).toBe(false)
    })
  })
}) 