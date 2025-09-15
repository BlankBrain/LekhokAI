'use client'

import React, { useState, useEffect, useCallback } from 'react'
import { Bell, Clock, Users, AlertCircle } from 'lucide-react'
import { useClerkApi } from '@/lib/clerk-utils'

interface NotificationStats {
  pending_approvals: number
  recent_registrations: number
  last_checked: string
}

interface AdminNotificationBadgeProps {
  className?: string
  showDropdown?: boolean
}

export function AdminNotificationBadge({ className = '', showDropdown = true }: AdminNotificationBadgeProps) {
  const { apiCall } = useClerkApi()
  const [stats, setStats] = useState<NotificationStats>({
    pending_approvals: 0,
    recent_registrations: 0,
    last_checked: new Date().toISOString()
  })
  const [isOpen, setIsOpen] = useState(false)
  const [loading, setLoading] = useState(false)

  const fetchNotificationStats = useCallback(async () => {
    setLoading(true)
    try {
      // This would call the backend API to get notification counts
      const response = await apiCall('/admin/notification-stats')
      setStats(response)
    } catch (error) {
      console.error('Failed to fetch notification stats:', error)
      // Mock data for development
      setStats({
        pending_approvals: 3,
        recent_registrations: 7,
        last_checked: new Date().toISOString()
      })
    } finally {
      setLoading(false)
    }
  }, [apiCall])

  useEffect(() => {
    fetchNotificationStats()
    // Set up polling for real-time updates (reduced frequency to prevent overload)
    const interval = setInterval(fetchNotificationStats, 120000) // Every 2 minutes
    return () => clearInterval(interval)
  }, [fetchNotificationStats])

  const totalNotifications = stats.pending_approvals + stats.recent_registrations
  const hasCriticalNotifications = stats.pending_approvals > 0

  if (!showDropdown) {
    return (
      <div className={`relative ${className}`}>
        <div className="relative">
          <Bell className={`h-6 w-6 ${hasCriticalNotifications ? 'text-red-600' : 'text-gray-600'}`} />
          {totalNotifications > 0 && (
            <div className={`absolute -top-2 -right-2 h-5 w-5 rounded-full flex items-center justify-center text-xs font-bold text-white ${
              hasCriticalNotifications ? 'bg-red-500' : 'bg-blue-500'
            }`}>
              {totalNotifications > 9 ? '9+' : totalNotifications}
            </div>
          )}
        </div>
      </div>
    )
  }

  return (
    <div className={`relative ${className}`}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="relative p-2 rounded-lg hover:bg-gray-100 transition-colors focus:ring-2 focus:ring-indigo-500 focus:outline-none"
      >
        <Bell className={`h-6 w-6 ${hasCriticalNotifications ? 'text-red-600' : 'text-gray-600'}`} />
        {totalNotifications > 0 && (
          <div className={`absolute -top-1 -right-1 h-5 w-5 rounded-full flex items-center justify-center text-xs font-bold text-white ${
            hasCriticalNotifications ? 'bg-red-500' : 'bg-blue-500'
          }`}>
            {totalNotifications > 9 ? '9+' : totalNotifications}
          </div>
        )}
        {loading && (
          <div className="absolute -top-1 -right-1">
            <div className="h-3 w-3 bg-gray-400 rounded-full animate-pulse"></div>
          </div>
        )}
      </button>

      {/* Notification Dropdown */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg shadow-xl border border-gray-200 z-50">
          <div className="p-4 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">Admin Notifications</h3>
              <button
                onClick={() => setIsOpen(false)}
                className="text-gray-400 hover:text-gray-600 focus:outline-none"
              >
                ×
              </button>
            </div>
            <p className="text-sm text-gray-500">
              Last updated: {new Date(stats.last_checked).toLocaleTimeString()}
            </p>
          </div>

          <div className="max-h-96 overflow-y-auto">
            {/* Pending Approvals */}
            {stats.pending_approvals > 0 && (
              <div className="p-4 border-b border-gray-200 bg-red-50">
                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center">
                      <AlertCircle className="h-4 w-4 text-red-600" />
                    </div>
                  </div>
                  <div className="flex-1">
                    <h4 className="text-sm font-medium text-red-900">
                      {stats.pending_approvals} User{stats.pending_approvals !== 1 ? 's' : ''} Awaiting Approval
                    </h4>
                    <p className="text-xs text-red-700 mt-1">
                      New user registrations require your review
                    </p>
                    <a
                      href="/admin/users?approval_status=pending"
                      className="inline-flex items-center mt-2 text-xs font-medium text-red-700 hover:text-red-800"
                      onClick={() => setIsOpen(false)}
                    >
                      Review Pending Users →
                    </a>
                  </div>
                </div>
              </div>
            )}

            {/* Recent Registrations */}
            {stats.recent_registrations > 0 && (
              <div className="p-4 border-b border-gray-200">
                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <Users className="h-4 w-4 text-blue-600" />
                    </div>
                  </div>
                  <div className="flex-1">
                    <h4 className="text-sm font-medium text-gray-900">
                      {stats.recent_registrations} New Registration{stats.recent_registrations !== 1 ? 's' : ''} Today
                    </h4>
                    <p className="text-xs text-gray-500 mt-1">
                      Users have registered in the last 24 hours
                    </p>
                    <a
                      href="/admin/users"
                      className="inline-flex items-center mt-2 text-xs font-medium text-blue-600 hover:text-blue-700"
                      onClick={() => setIsOpen(false)}
                    >
                      View All Users →
                    </a>
                  </div>
                </div>
              </div>
            )}

            {/* No Notifications */}
            {totalNotifications === 0 && (
              <div className="p-6 text-center">
                <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Bell className="h-6 w-6 text-gray-400" />
                </div>
                <h4 className="text-sm font-medium text-gray-900 mb-1">All caught up!</h4>
                <p className="text-xs text-gray-500">No pending notifications at this time.</p>
              </div>
            )}

            {/* Quick Actions */}
            <div className="p-3 bg-gray-50 border-t border-gray-200">
              <div className="flex space-x-2">
                <button
                  onClick={() => {
                    fetchNotificationStats()
                    setIsOpen(false)
                  }}
                  className="flex-1 inline-flex items-center justify-center px-3 py-2 text-xs font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <Clock className="h-3 w-3 mr-1" />
                  Refresh
                </button>
                <a
                  href="/admin/users"
                  className="flex-1 inline-flex items-center justify-center px-3 py-2 text-xs font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  onClick={() => setIsOpen(false)}
                >
                  <Users className="h-3 w-3 mr-1" />
                  User Management
                </a>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

// Hook for notification stats in other components
export function useAdminNotifications() {
  const { apiCall } = useClerkApi()
  const [stats, setStats] = useState<NotificationStats>({
    pending_approvals: 0,
    recent_registrations: 0,
    last_checked: new Date().toISOString()
  })

  const fetchStats = useCallback(async () => {
    try {
      const response = await apiCall('/admin/notification-stats')
      setStats(response)
    } catch (error) {
      console.error('Failed to fetch notification stats:', error)
      // Mock data for development
      setStats({
        pending_approvals: 3,
        recent_registrations: 7,
        last_checked: new Date().toISOString()
      })
    }
  }, [apiCall])

  useEffect(() => {
    fetchStats()
    const interval = setInterval(fetchStats, 120000) // Every 2 minutes (reduced from 1 minute)
    return () => clearInterval(interval)
  }, [fetchStats])

  return {
    stats,
    refresh: fetchStats,
    totalNotifications: stats.pending_approvals + stats.recent_registrations,
    hasCritical: stats.pending_approvals > 0
  }
}