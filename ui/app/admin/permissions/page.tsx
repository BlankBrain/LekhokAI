'use client'

import React, { useState, useEffect } from 'react'
import { useAuth } from '@/lib/auth'
import {
  Shield,
  Users,
  Building2,
  Settings,
  FileText,
  Check,
  X,
  Edit,
  Save,
  RotateCcw
} from 'lucide-react'

interface Permission {
  id: number
  name: string
  description: string
  resource: string
  action: string
}

interface PermissionsMatrix {
  permissionsByResource: Record<string, Permission[]>
  rolePermissions: Record<string, string[]>
  roles: string[]
}

export default function PermissionsManagement() {
  const { user: currentUser } = useAuth()
  const [permissionsMatrix, setPermissionsMatrix] = useState<PermissionsMatrix | null>(null)
  const [loading, setLoading] = useState(true)
  const [editMode, setEditMode] = useState(false)
  const [changes, setChanges] = useState<Record<string, string[]>>({})

  useEffect(() => {
    fetchPermissions()
  }, [])

  const fetchPermissions = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/auth/admin/permissions', {
        credentials: 'include'
      })

      if (response.ok) {
        const data = await response.json()
        setPermissionsMatrix(data)
        // Initialize changes state
        const initialChanges: Record<string, string[]> = {}
        data.roles.forEach((role: string) => {
          initialChanges[role] = [...(data.rolePermissions[role] || [])]
        })
        setChanges(initialChanges)
      }
    } catch (error) {
      console.error('Failed to fetch permissions:', error)
    } finally {
      setLoading(false)
    }
  }

  const togglePermission = (role: string, permissionName: string) => {
    if (!editMode) return

    setChanges(prev => {
      const rolePermissions = prev[role] || []
      const hasPermission = rolePermissions.includes(permissionName)
      
      if (hasPermission) {
        return {
          ...prev,
          [role]: rolePermissions.filter(p => p !== permissionName)
        }
      } else {
        return {
          ...prev,
          [role]: [...rolePermissions, permissionName]
        }
      }
    })
  }

  const saveChanges = async () => {
    try {
      const response = await fetch('/api/auth/admin/permissions', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ rolePermissions: changes })
      })

      if (response.ok) {
        setEditMode(false)
        fetchPermissions() // Refresh data
      }
    } catch (error) {
      console.error('Failed to save permissions:', error)
    }
  }

  const resetChanges = () => {
    if (permissionsMatrix) {
      const resetChanges: Record<string, string[]> = {}
      permissionsMatrix.roles.forEach(role => {
        resetChanges[role] = [...(permissionsMatrix.rolePermissions[role] || [])]
      })
      setChanges(resetChanges)
    }
  }

  const hasPermission = (role: string, permissionName: string) => {
    return editMode 
      ? changes[role]?.includes(permissionName) 
      : permissionsMatrix?.rolePermissions[role]?.includes(permissionName)
  }

  const getRoleColor = (role: string) => {
    const colors = {
      general_user: 'bg-blue-100 text-blue-800',
      organization_user: 'bg-purple-100 text-purple-800',
      super_admin: 'bg-red-100 text-red-800'
    }
    return colors[role as keyof typeof colors] || 'bg-gray-100 text-gray-800'
  }

  const getResourceIcon = (resource: string) => {
    const icons = {
      users: Users,
      organizations: Building2,
      system: Settings,
      audit: FileText,
      permissions: Shield
    }
    return icons[resource as keyof typeof icons] || Shield
  }

  if (currentUser?.role !== 'super_admin') {
    return (
      <div className="text-center py-12">
        <Shield className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">Access Denied</h3>
        <p className="mt-1 text-sm text-gray-500">
          Only super administrators can manage permissions.
        </p>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Permissions Management</h1>
          <p className="mt-1 text-sm text-gray-600">
            Manage role-based permissions and access controls
          </p>
        </div>
        <div className="flex space-x-3">
          {editMode ? (
            <>
              <button
                onClick={resetChanges}
                className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                <RotateCcw className="h-4 w-4 mr-2" />
                Reset
              </button>
              <button
                onClick={saveChanges}
                className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700"
              >
                <Save className="h-4 w-4 mr-2" />
                Save Changes
              </button>
              <button
                onClick={() => setEditMode(false)}
                className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                Cancel
              </button>
            </>
          ) : (
            <button
              onClick={() => setEditMode(true)}
              className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
            >
              <Edit className="h-4 w-4 mr-2" />
              Edit Permissions
            </button>
          )}
        </div>
      </div>

      {/* Permissions Matrix */}
      {permissionsMatrix && (
        <div className="bg-white shadow rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-medium text-gray-900">Role-Based Permissions Matrix</h3>
            <p className="text-sm text-gray-600">
              {editMode ? 'Click on permissions to toggle them for each role' : 'View current permissions by role and resource'}
            </p>
          </div>
          
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="sticky left-0 bg-gray-50 px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Permission
                  </th>
                  {permissionsMatrix.roles.map((role) => (
                    <th key={role} className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getRoleColor(role)}`}>
                        {role.replace('_', ' ')}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {Object.entries(permissionsMatrix.permissionsByResource).map(([resource, permissions]) => (
                  <React.Fragment key={resource}>
                    <tr className="bg-gray-50">
                      <td colSpan={permissionsMatrix.roles.length + 1} className="px-6 py-3">
                        <div className="flex items-center">
                          {React.createElement(getResourceIcon(resource), { className: "h-5 w-5 text-gray-600 mr-2" })}
                          <span className="text-sm font-medium text-gray-900 uppercase">
                            {resource}
                          </span>
                        </div>
                      </td>
                    </tr>
                    {permissions.map((permission) => (
                      <tr key={permission.id} className="hover:bg-gray-50">
                        <td className="sticky left-0 bg-white px-6 py-4">
                          <div>
                            <div className="text-sm font-medium text-gray-900">
                              {permission.name}
                            </div>
                            <div className="text-sm text-gray-500">
                              {permission.description}
                            </div>
                          </div>
                        </td>
                        {permissionsMatrix.roles.map((role) => (
                          <td key={role} className="px-6 py-4 text-center">
                            <button
                              onClick={() => togglePermission(role, permission.name)}
                              disabled={!editMode}
                              className={`inline-flex items-center justify-center w-8 h-8 rounded-full transition-colors ${
                                hasPermission(role, permission.name)
                                  ? 'bg-green-100 text-green-600 hover:bg-green-200'
                                  : 'bg-gray-100 text-gray-400 hover:bg-gray-200'
                              } ${editMode ? 'cursor-pointer' : 'cursor-default'}`}
                            >
                              {hasPermission(role, permission.name) ? (
                                <Check className="h-4 w-4" />
                              ) : (
                                <X className="h-4 w-4" />
                              )}
                            </button>
                          </td>
                        ))}
                      </tr>
                    ))}
                  </React.Fragment>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Role Descriptions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Users className="h-6 w-6 text-blue-600 mr-3" />
            <h3 className="text-lg font-medium text-gray-900">General User</h3>
          </div>
          <p className="text-sm text-gray-600">
            Basic users with access to story generation and personal content management. 
            Limited administrative capabilities.
          </p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Building2 className="h-6 w-6 text-purple-600 mr-3" />
            <h3 className="text-lg font-medium text-gray-900">Organization User</h3>
          </div>
          <p className="text-sm text-gray-600">
            Organization administrators who can manage users within their organization,
            view analytics, and handle user approvals.
          </p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Shield className="h-6 w-6 text-red-600 mr-3" />
            <h3 className="text-lg font-medium text-gray-900">Super Admin</h3>
          </div>
          <p className="text-sm text-gray-600">
            Full system administrators with complete access to all features,
            user management, system settings, and security controls.
          </p>
        </div>
      </div>
    </div>
  )
} 