'use client'

import React, { useState, useEffect } from 'react'
import { useAuth } from '@/lib/auth'
import Link from 'next/link'
import {
  Users,
  UserPlus,
  Building2,
  Activity,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock,
  Ban
} from 'lucide-react'

interface DashboardStats {
  totalUsers: number
  pendingUsers: number
  activeUsers: number
  suspendedUsers: number
  totalOrganizations: number
  activeOrganizations: number
  recentActivity: ActivityItem[]
}

interface ActivityItem {
  id: string
  action: string
  user: string
  timestamp: string
  type: 'user_created' | 'user_approved' | 'user_suspended' | 'org_created'
}

export default function AdminDashboard() {
  const { user } = useAuth()
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardStats()
  }, [])

  const fetchDashboardStats = async () => {
    try {
      const response = await fetch('/api/auth/admin/dashboard-stats', {
        credentials: 'include'
      })
      if (response.ok) {
        const data = await response.json()
        setStats(data)
      }
    } catch (error) {
      console.error('Failed to fetch dashboard stats:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  const quickActions = [
    {
      name: 'Create User',
      href: '/admin/users/create',
      icon: UserPlus,
      description: 'Add a new user to the system',
      color: 'bg-blue-500 hover:bg-blue-600'
    },
    {
      name: 'Manage Users',
      href: '/admin/users',
      icon: Users,
      description: 'View and manage all users',
      color: 'bg-green-500 hover:bg-green-600'
    },
    {
      name: 'View Analytics',
      href: '/admin/analytics',
      icon: TrendingUp,
      description: 'Check system usage analytics',
      color: 'bg-purple-500 hover:bg-purple-600'
    }
  ]

  // Add organization management for super admins
  if (user?.role === 'super_admin') {
    quickActions.push({
      name: 'Manage Organizations',
      href: '/admin/organizations',
      icon: Building2,
      description: 'Manage organizations and settings',
      color: 'bg-orange-500 hover:bg-orange-600'
    })
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="mt-1 text-sm text-gray-600">
          Welcome back, {user?.full_name || user?.first_name}. Here's what's happening with your system.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Users className="h-6 w-6 text-gray-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Total Users
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stats?.totalUsers || 0}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Clock className="h-6 w-6 text-yellow-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Pending Approval
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stats?.pendingUsers || 0}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <CheckCircle className="h-6 w-6 text-green-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Active Users
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stats?.activeUsers || 0}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Ban className="h-6 w-6 text-red-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Suspended Users
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stats?.suspendedUsers || 0}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>

        {user?.role === 'super_admin' && (
          <>
            <div className="bg-white overflow-hidden shadow rounded-lg">
              <div className="p-5">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <Building2 className="h-6 w-6 text-blue-400" />
                  </div>
                  <div className="ml-5 w-0 flex-1">
                    <dl>
                      <dt className="text-sm font-medium text-gray-500 truncate">
                        Organizations
                      </dt>
                      <dd className="text-lg font-medium text-gray-900">
                        {stats?.totalOrganizations || 0}
                      </dd>
                    </dl>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white overflow-hidden shadow rounded-lg">
              <div className="p-5">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <Activity className="h-6 w-6 text-indigo-400" />
                  </div>
                  <div className="ml-5 w-0 flex-1">
                    <dl>
                      <dt className="text-sm font-medium text-gray-500 truncate">
                        Active Orgs
                      </dt>
                      <dd className="text-lg font-medium text-gray-900">
                        {stats?.activeOrganizations || 0}
                      </dd>
                    </dl>
                  </div>
                </div>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Quick Actions */}
      <div>
        <h2 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {quickActions.map((action) => {
            const Icon = action.icon
            return (
              <Link
                key={action.name}
                href={action.href}
                className={`${action.color} text-white rounded-lg p-6 hover:shadow-lg transition-shadow`}
              >
                <div className="flex items-center">
                  <Icon className="h-8 w-8 mr-4" />
                  <div>
                    <h3 className="text-lg font-semibold">{action.name}</h3>
                    <p className="text-sm opacity-90">{action.description}</p>
                  </div>
                </div>
              </Link>
            )
          })}
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-medium text-gray-900">Recent Activity</h2>
        </div>
        <div className="px-6 py-4">
          {stats?.recentActivity && stats.recentActivity.length > 0 ? (
            <div className="space-y-3">
              {stats.recentActivity.map((activity) => (
                <div key={activity.id} className="flex items-center justify-between">
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      {activity.type === 'user_created' && (
                        <UserPlus className="h-5 w-5 text-green-500" />
                      )}
                      {activity.type === 'user_approved' && (
                        <CheckCircle className="h-5 w-5 text-blue-500" />
                      )}
                      {activity.type === 'user_suspended' && (
                        <AlertTriangle className="h-5 w-5 text-red-500" />
                      )}
                      {activity.type === 'org_created' && (
                        <Building2 className="h-5 w-5 text-purple-500" />
                      )}
                    </div>
                    <div className="ml-3">
                      <p className="text-sm text-gray-900">{activity.action}</p>
                      <p className="text-xs text-gray-500">{activity.user}</p>
                    </div>
                  </div>
                  <div className="text-xs text-gray-500">
                    {new Date(activity.timestamp).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">
              No recent activity to display
            </p>
          )}
        </div>
        <div className="px-6 py-3 border-t border-gray-200">
          <Link
            href="/admin/audit"
            className="text-sm text-indigo-600 hover:text-indigo-500"
          >
            View all activity →
          </Link>
        </div>
      </div>
    </div>
  )
} 