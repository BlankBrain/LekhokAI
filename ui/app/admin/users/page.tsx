'use client'

import React, { useState, useEffect } from 'react'
import { useClerkApi } from '@/lib/clerk-utils'
import { ClerkProtectedRoute } from '@/components/ClerkProtectedRoute'
import { useUser } from '@clerk/nextjs'
import {
  Users,
  Search,
  CheckCircle,
  XCircle,
  Pause,
  Mail,
  Clock,
  AlertCircle,
  Download,
  Filter,
  User,
  Shield,
  Crown
} from 'lucide-react'

interface ClerkUser {
  id: string
  email: string
  firstName: string
  lastName: string
  fullName: string
  imageUrl: string
  createdAt: number
  lastSignInAt?: number
  emailVerified: boolean
  publicMetadata: {
    role?: 'general_user' | 'organization_user' | 'super_admin'
    is_approved?: boolean
    is_active?: boolean
    status?: 'pending' | 'approved' | 'rejected' | 'suspended'
    organization_id?: number
    organization_name?: string
    approval_date?: string
    approved_by?: string
  }
}

interface UsersResponse {
  data: ClerkUser[]
  totalCount: number
}

interface UserFilters {
  approval: string
  role: string
  search: string
}

interface ActionModalState {
  isOpen: boolean
  userId: string | null
  action: 'approve' | 'reject' | 'suspend' | 'activate' | null
  userEmail: string
}

export default function UserManagement() {
  const { user: currentUser } = useUser()
  const { apiCall } = useClerkApi()
  const [users, setUsers] = useState<ClerkUser[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedUsers, setSelectedUsers] = useState<string[]>([])
  const [actionModal, setActionModal] = useState<ActionModalState>({ isOpen: false, userId: null, action: null, userEmail: '' })
  const [rejectReason, setRejectReason] = useState('')
  const [stats, setStats] = useState({
    total: 0,
    pending: 0,
    approved: 0,
    rejected: 0,
    suspended: 0
  })
  
  // Pagination
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [totalUsers, setTotalUsers] = useState(0)
  
  // Filters
  const [filters, setFilters] = useState<UserFilters>({
    approval: '',
    role: '',
    search: ''
  })

  useEffect(() => {
    fetchUsers()
  }, [currentPage, filters])

  const fetchUsers = async () => {
    setLoading(true)
    try {
      const queryParams = new URLSearchParams({
        limit: '20',
        offset: ((currentPage - 1) * 20).toString(),
        ...(filters.search && { query: filters.search }),
        ...(filters.role && { role: filters.role }),
        ...(filters.approval && { approval_status: filters.approval })
      })

      // Use Clerk's Users API through our backend proxy
      const response = await apiCall(`/admin/clerk-users?${queryParams}`)
      
      setUsers(response.data || [])
      setTotalUsers(response.totalCount || 0)
      setTotalPages(Math.ceil((response.totalCount || 0) / 20))
      
      // Calculate stats
      const newStats = response.data.reduce((acc: any, user: ClerkUser) => {
        acc.total++
        const status = user.publicMetadata.status || 'pending'
        if (status in acc) acc[status]++
        return acc
      }, { total: 0, pending: 0, approved: 0, rejected: 0, suspended: 0 })
      
      setStats(newStats)
    } catch (error) {
      console.error('Failed to fetch users:', error)
      setUsers([])
      setTotalUsers(0)
      setTotalPages(0)
    } finally {
      setLoading(false)
    }
  }

  const handleUserAction = async (userId: string, action: string, reason?: string) => {
    try {
      const payload = {
        user_id: userId,
        action,
        ...(reason && { reason }),
        approved_by: currentUser?.id
      }
      
      await apiCall('/admin/manage-user', {
        method: 'POST',
        body: JSON.stringify(payload)
      })
      
      // Close modal and refresh users
      setActionModal({ isOpen: false, userId: null, action: null, userEmail: '' })
      setRejectReason('')
      await fetchUsers()
    } catch (error) {
      console.error('Failed to perform user action:', error)
      alert('Failed to perform action. Please try again.')
    }
  }

  const handleBulkAction = async (action: string) => {
    if (selectedUsers.length === 0) return

    try {
      const promises = selectedUsers.map(userId =>
        handleUserAction(userId, action)
      )
      await Promise.all(promises)
      setSelectedUsers([])
    } catch (error) {
      console.error('Failed to perform bulk action:', error)
      alert('Some actions may have failed. Please refresh and try again.')
    }
  }

  const toggleUserSelection = (userId: string) => {
    setSelectedUsers(prev =>
      prev.includes(userId)
        ? prev.filter(id => id !== userId)
        : [...prev, userId]
    )
  }

  const toggleSelectAll = () => {
    setSelectedUsers(
      selectedUsers.length === users.length
        ? []
        : users.map(user => user.id)
    )
  }

  const getStatusBadge = (user: ClerkUser) => {
    const status = user.publicMetadata.status || 'pending'
    const isApproved = user.publicMetadata.is_approved
    
    if (status === 'approved' || isApproved) {
      return 'bg-green-100 text-green-800 border border-green-200'
    }
    if (status === 'pending') {
      return 'bg-yellow-100 text-yellow-800 border border-yellow-200'
    }
    if (status === 'suspended') {
      return 'bg-red-100 text-red-800 border border-red-200'
    }
    if (status === 'rejected') {
      return 'bg-gray-100 text-gray-800 border border-gray-200'
    }
    return 'bg-yellow-100 text-yellow-800 border border-yellow-200' // default to pending
  }

  const getRoleBadge = (role: string) => {
    const badges = {
      general_user: 'bg-blue-100 text-blue-800 border border-blue-200',
      organization_user: 'bg-purple-100 text-purple-800 border border-purple-200',
      super_admin: 'bg-red-100 text-red-800 border border-red-200'
    }
    return badges[role as keyof typeof badges] || badges.general_user
  }

  const getRoleIcon = (role: string) => {
    if (role === 'super_admin') return <Crown className="h-3 w-3" />
    if (role === 'organization_user') return <Shield className="h-3 w-3" />
    return <User className="h-3 w-3" />
  }
  
  const getStatusText = (user: ClerkUser) => {
    const status = user.publicMetadata.status || 'pending'
    const isApproved = user.publicMetadata.is_approved
    
    if (status === 'approved' || isApproved) return 'Approved'
    if (status === 'pending') return 'Pending Approval'
    if (status === 'suspended') return 'Suspended'
    if (status === 'rejected') return 'Rejected'
    return 'Pending Approval'
  }
  
  const openActionModal = (userId: string, action: 'approve' | 'reject' | 'suspend' | 'activate', userEmail: string) => {
    setActionModal({ isOpen: true, userId, action, userEmail })
  }
  
  const confirmAction = () => {
    if (actionModal.userId && actionModal.action) {
      const reason = actionModal.action === 'reject' ? rejectReason : undefined
      handleUserAction(actionModal.userId, actionModal.action, reason)
    }
  }
  
  const getCurrentUserRole = () => {
    return currentUser?.publicMetadata?.role as string || 'general_user'
  }

  return (
    <ClerkProtectedRoute requireRole="organization_user">
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:justify-between sm:items-start gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">User Management</h1>
            <p className="mt-1 text-sm text-gray-600">
              Manage user approvals, roles, and permissions
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => fetchUsers()}
              className="inline-flex items-center px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
            >
              <Clock className="h-4 w-4 mr-2" />
              Refresh
            </button>
            <button className="inline-flex items-center px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50">
              <Download className="h-4 w-4 mr-2" />
              Export
            </button>
          </div>
        </div>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <div className="bg-white p-4 rounded-lg shadow border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Users</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
              </div>
              <Users className="h-8 w-8 text-blue-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Pending Approval</p>
                <p className="text-2xl font-bold text-yellow-600">{stats.pending}</p>
              </div>
              <Clock className="h-8 w-8 text-yellow-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Approved</p>
                <p className="text-2xl font-bold text-green-600">{stats.approved}</p>
              </div>
              <CheckCircle className="h-8 w-8 text-green-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Rejected</p>
                <p className="text-2xl font-bold text-gray-600">{stats.rejected}</p>
              </div>
              <XCircle className="h-8 w-8 text-gray-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Suspended</p>
                <p className="text-2xl font-bold text-red-600">{stats.suspended}</p>
              </div>
              <Pause className="h-8 w-8 text-red-500" />
            </div>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white p-4 rounded-lg shadow border">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Search Users
              </label>
              <div className="relative">
                <Search className="h-4 w-4 absolute left-3 top-3 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search by email, name..."
                  className="pl-10 w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  value={filters.search}
                  onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Approval Status
              </label>
              <select
                className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                value={filters.approval}
                onChange={(e) => setFilters(prev => ({ ...prev, approval: e.target.value }))}
              >
                <option value="">All Statuses</option>
                <option value="pending">Pending Approval</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
                <option value="suspended">Suspended</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Role
              </label>
              <select
                className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                value={filters.role}
                onChange={(e) => setFilters(prev => ({ ...prev, role: e.target.value }))}
              >
                <option value="">All Roles</option>
                <option value="general_user">General User</option>
                <option value="organization_user">Organization User</option>
                {getCurrentUserRole() === 'super_admin' && (
                  <option value="super_admin">Super Admin</option>
                )}
              </select>
            </div>
            <div className="flex items-end">
              <button
                onClick={() => setFilters({ approval: '', role: '', search: '' })}
                className="w-full px-3 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:ring-2 focus:ring-indigo-500"
              >
                Clear Filters
              </button>
            </div>
          </div>
        </div>

        {/* Bulk Actions */}
        {selectedUsers.length > 0 && (
          <div className="bg-indigo-50 border border-indigo-200 rounded-lg p-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="flex items-center">
                <AlertCircle className="h-5 w-5 text-indigo-600 mr-2" />
                <span className="text-sm font-medium text-indigo-900">
                  {selectedUsers.length} user{selectedUsers.length !== 1 ? 's' : ''} selected
                </span>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => handleBulkAction('approve')}
                  className="inline-flex items-center px-3 py-1 border border-transparent text-xs font-medium rounded-md text-green-700 bg-green-100 hover:bg-green-200 focus:ring-2 focus:ring-green-500"
                >
                  <CheckCircle className="h-3 w-3 mr-1" />
                  Approve All
                </button>
                <button
                  onClick={() => handleBulkAction('suspend')}
                  className="inline-flex items-center px-3 py-1 border border-transparent text-xs font-medium rounded-md text-yellow-700 bg-yellow-100 hover:bg-yellow-200 focus:ring-2 focus:ring-yellow-500"
                >
                  <Pause className="h-3 w-3 mr-1" />
                  Suspend All
                </button>
                <button
                  onClick={() => handleBulkAction('reject')}
                  className="inline-flex items-center px-3 py-1 border border-transparent text-xs font-medium rounded-md text-red-700 bg-red-100 hover:bg-red-200 focus:ring-2 focus:ring-red-500"
                >
                  <XCircle className="h-3 w-3 mr-1" />
                  Reject All
                </button>
                <button
                  onClick={() => setSelectedUsers([])}
                  className="inline-flex items-center px-3 py-1 border border-gray-300 text-xs font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:ring-2 focus:ring-indigo-500"
                >
                  Clear Selection
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Users Table */}
        <div className="bg-white shadow rounded-lg border overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  <input
                    type="checkbox"
                    checked={selectedUsers.length === users.length && users.length > 0}
                    onChange={toggleSelectAll}
                    className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                  />
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  User Details
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Role
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Registration
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Last Active
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {loading ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center">
                    <div className="flex flex-col items-center justify-center space-y-3">
                      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
                      <p className="text-sm text-gray-500">Loading users...</p>
                    </div>
                  </td>
                </tr>
              ) : users.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center">
                    <div className="flex flex-col items-center justify-center space-y-3">
                      <Users className="h-12 w-12 text-gray-400" />
                      <p className="text-lg font-medium text-gray-500">No users found</p>
                      <p className="text-sm text-gray-400">
                        {filters.search || filters.approval || filters.role 
                          ? 'Try adjusting your filters' 
                          : 'No users have registered yet'}
                      </p>
                    </div>
                  </td>
                </tr>
              ) : (
                users.map((user) => {
                  const status = user.publicMetadata.status || 'pending'
                  const isApproved = user.publicMetadata.is_approved
                  const role = user.publicMetadata.role || 'general_user'
                  
                  return (
                    <tr key={user.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <input
                          type="checkbox"
                          checked={selectedUsers.includes(user.id)}
                          onChange={() => toggleUserSelection(user.id)}
                          className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                        />
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <div className="flex-shrink-0 h-10 w-10">
                            {user.imageUrl ? (
                              <img
                                className="h-10 w-10 rounded-full object-cover"
                                src={user.imageUrl}
                                alt=""
                              />
                            ) : (
                              <div className="h-10 w-10 rounded-full bg-gray-300 flex items-center justify-center">
                                <span className="text-sm font-medium text-gray-700">
                                  {user.firstName?.[0] || 'U'}{user.lastName?.[0] || ''}
                                </span>
                              </div>
                            )}
                          </div>
                          <div className="ml-4">
                            <div className="text-sm font-medium text-gray-900">
                              {user.fullName || `${user.firstName} ${user.lastName}`}
                            </div>
                            <div className="text-sm text-gray-500">{user.email}</div>
                            <div className="flex items-center space-x-2 mt-1">
                              {!user.emailVerified && (
                                <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-yellow-100 text-yellow-800">
                                  <Mail className="h-3 w-3 mr-1" />
                                  Unverified
                                </span>
                              )}
                              {status === 'pending' && (
                                <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                                  <Clock className="h-3 w-3 mr-1" />
                                  Awaiting Review
                                </span>
                              )}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getRoleBadge(role)}`}>
                          {getRoleIcon(role)}
                          <span className="ml-1">
                            {role.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          </span>
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusBadge(user)}`}>
                          {getStatusText(user)}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <div>
                          {new Date(user.createdAt).toLocaleDateString()}
                        </div>
                        <div className="text-xs text-gray-400">
                          {new Date(user.createdAt).toLocaleTimeString()}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {user.lastSignInAt ? (
                          <div>
                            <div>{new Date(user.lastSignInAt).toLocaleDateString()}</div>
                            <div className="text-xs text-gray-400">
                              {new Date(user.lastSignInAt).toLocaleTimeString()}
                            </div>
                          </div>
                        ) : (
                          <span className="text-gray-400">Never</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <div className="flex items-center justify-end space-x-2">
                          {(status === 'pending' || (!isApproved && status !== 'rejected')) && (
                            <>
                              <button
                                onClick={() => openActionModal(user.id, 'approve', user.email)}
                                className="text-green-600 hover:text-green-900 p-1 rounded hover:bg-green-50"
                                title="Approve User"
                              >
                                <CheckCircle className="h-4 w-4" />
                              </button>
                              <button
                                onClick={() => openActionModal(user.id, 'reject', user.email)}
                                className="text-red-600 hover:text-red-900 p-1 rounded hover:bg-red-50"
                                title="Reject User"
                              >
                                <XCircle className="h-4 w-4" />
                              </button>
                            </>
                          )}
                          {(status === 'approved' || isApproved) && status !== 'suspended' && (
                            <button
                              onClick={() => openActionModal(user.id, 'suspend', user.email)}
                              className="text-yellow-600 hover:text-yellow-900 p-1 rounded hover:bg-yellow-50"
                              title="Suspend User"
                            >
                              <Pause className="h-4 w-4" />
                            </button>
                          )}
                          {status === 'suspended' && (
                            <button
                              onClick={() => openActionModal(user.id, 'activate', user.email)}
                              className="text-green-600 hover:text-green-900 p-1 rounded hover:bg-green-50"
                              title="Activate User"
                            >
                              <CheckCircle className="h-4 w-4" />
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="bg-white px-6 py-3 border-t border-gray-200">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <div className="text-sm text-gray-700">
                  Showing {((currentPage - 1) * 20) + 1} to {Math.min(currentPage * 20, totalUsers)} of {totalUsers} users
                </div>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                    disabled={currentPage === 1}
                    className="px-3 py-1 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Previous
                  </button>
                  <span className="text-sm text-gray-700">
                    Page {currentPage} of {totalPages}
                  </span>
                  <button
                    onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                    disabled={currentPage === totalPages}
                    className="px-3 py-1 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Next
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
        
        {/* Action Confirmation Modal */}
        {actionModal.isOpen && (
          <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50 flex items-center justify-center p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-auto">
              <div className="p-6">
                <div className="flex items-center mb-4">
                  {actionModal.action === 'approve' && <CheckCircle className="h-6 w-6 text-green-600 mr-3" />}
                  {actionModal.action === 'reject' && <XCircle className="h-6 w-6 text-red-600 mr-3" />}
                  {actionModal.action === 'suspend' && <Pause className="h-6 w-6 text-yellow-600 mr-3" />}
                  {actionModal.action === 'activate' && <CheckCircle className="h-6 w-6 text-green-600 mr-3" />}
                  <h3 className="text-lg font-medium text-gray-900 capitalize">
                    {actionModal.action} User
                  </h3>
                </div>
                
                <div className="mb-4">
                  <p className="text-sm text-gray-600 mb-2">
                    Are you sure you want to <strong>{actionModal.action}</strong> this user?
                  </p>
                  <div className="bg-gray-50 p-3 rounded-md">
                    <p className="text-sm font-medium text-gray-900">{actionModal.userEmail}</p>
                  </div>
                </div>
                
                {actionModal.action === 'reject' && (
                  <div className="mb-4">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Rejection Reason (Optional)
                    </label>
                    <textarea
                      value={rejectReason}
                      onChange={(e) => setRejectReason(e.target.value)}
                      placeholder="Provide a reason for rejection..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-red-500 focus:border-transparent"
                      rows={3}
                    />
                  </div>
                )}
                
                <div className="flex justify-end space-x-3">
                  <button
                    onClick={() => {
                      setActionModal({ isOpen: false, userId: null, action: null, userEmail: '' })
                      setRejectReason('')
                    }}
                    className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:ring-2 focus:ring-indigo-500"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={confirmAction}
                    className={`px-4 py-2 text-sm font-medium text-white rounded-md focus:ring-2 focus:ring-offset-2 ${
                      actionModal.action === 'approve' ? 'bg-green-600 hover:bg-green-700 focus:ring-green-500' :
                      actionModal.action === 'reject' ? 'bg-red-600 hover:bg-red-700 focus:ring-red-500' :
                      actionModal.action === 'suspend' ? 'bg-yellow-600 hover:bg-yellow-700 focus:ring-yellow-500' :
                      'bg-green-600 hover:bg-green-700 focus:ring-green-500'
                    }`}
                  >
                    Confirm {actionModal.action ? actionModal.action.charAt(0).toUpperCase() + actionModal.action.slice(1) : 'Action'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </ClerkProtectedRoute>
  )
}