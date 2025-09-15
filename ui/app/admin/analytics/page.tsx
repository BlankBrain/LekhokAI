'use client'

import React, { useState, useEffect } from 'react'
import { useUser } from '@/lib/auth'
import {
  TrendingUp,
  Users,
  Building2,
  Activity,
  Calendar,
  BarChart3,
  PieChart,
  LineChart,
  Filter,
  Download
} from 'lucide-react'

interface AnalyticsData {
  registrationTrends: Array<{ date: string; count: number }>
  usersByRole: Array<{ role: string; count: number }>
  authProviders: Array<{ provider: string; count: number }>
  activeUsers30d: number
  topOrganizations: Array<{ name: string; users: number }>
}

export default function Analytics() {
  const { user: currentUser } = useUser()
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [timeRange, setTimeRange] = useState('30d')

  useEffect(() => {
    fetchAnalytics()
  }, [timeRange])

  const fetchAnalytics = async () => {
    setLoading(true)
    try {
      const response = await fetch(`/api/auth/admin/analytics?range=${timeRange}`, {
        credentials: 'include'
      })

      if (response.ok) {
        const data = await response.json()
        setAnalytics(data)
      }
    } catch (error) {
      console.error('Failed to fetch analytics:', error)
    } finally {
      setLoading(false)
    }
  }

  const exportAnalytics = async () => {
    try {
      const response = await fetch('/api/auth/admin/analytics/export', {
        credentials: 'include'
      })
      
      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.style.display = 'none'
        a.href = url
        a.download = `analytics-${new Date().toISOString().split('T')[0]}.csv`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
      }
    } catch (error) {
      console.error('Failed to export analytics:', error)
    }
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
          <h1 className="text-2xl font-bold text-gray-900">System Analytics</h1>
          <p className="mt-1 text-sm text-gray-600">
            Insights into user activity, registrations, and system usage
          </p>
        </div>
        <div className="flex space-x-3">
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2 text-sm"
          >
            <option value="7d">Last 7 days</option>
            <option value="30d">Last 30 days</option>
            <option value="90d">Last 90 days</option>
            <option value="1y">Last year</option>
          </select>
          <button
            onClick={exportAnalytics}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            <Download className="h-4 w-4 mr-2" />
            Export
          </button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Activity className="h-6 w-6 text-green-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Active Users (30d)
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {analytics?.activeUsers30d || 0}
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
                <TrendingUp className="h-6 w-6 text-blue-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Total Registrations
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {analytics?.registrationTrends.reduce((sum, item) => sum + item.count, 0) || 0}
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
                <Users className="h-6 w-6 text-purple-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Total Users
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {analytics?.usersByRole.reduce((sum, item) => sum + item.count, 0) || 0}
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
                <Building2 className="h-6 w-6 text-orange-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Organizations
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {analytics?.topOrganizations.length || 0}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Registration Trends */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900 flex items-center">
              <LineChart className="h-5 w-5 mr-2" />
              Registration Trends
            </h3>
          </div>
          <div className="h-64 flex items-center justify-center">
            {analytics?.registrationTrends && analytics.registrationTrends.length > 0 ? (
              <div className="w-full">
                <div className="flex items-end justify-between h-48 space-x-1">
                  {analytics.registrationTrends.map((item, index) => {
                    const maxCount = Math.max(...analytics.registrationTrends.map(d => d.count))
                    const height = maxCount > 0 ? (item.count / maxCount) * 100 : 0
                    
                    return (
                      <div key={index} className="flex flex-col items-center flex-1">
                        <div
                          className="w-full bg-indigo-500 rounded-t"
                          style={{ height: `${height}%` }}
                          title={`${item.date}: ${item.count} registrations`}
                        />
                        <span className="text-xs text-gray-500 mt-2 transform -rotate-45 origin-left">
                          {new Date(item.date).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}
                        </span>
                      </div>
                    )
                  })}
                </div>
              </div>
            ) : (
              <p className="text-gray-500">No registration data available</p>
            )}
          </div>
        </div>

        {/* Users by Role */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900 flex items-center">
              <PieChart className="h-5 w-5 mr-2" />
              Users by Role
            </h3>
          </div>
          <div className="h-64">
            {analytics?.usersByRole && analytics.usersByRole.length > 0 ? (
              <div className="space-y-4">
                {analytics.usersByRole.map((item, index) => {
                  const total = analytics.usersByRole.reduce((sum, role) => sum + role.count, 0)
                  const percentage = total > 0 ? (item.count / total) * 100 : 0
                  const colors = ['bg-blue-500', 'bg-green-500', 'bg-purple-500', 'bg-orange-500']
                  
                  return (
                    <div key={index} className="flex items-center">
                      <div className={`w-4 h-4 rounded ${colors[index % colors.length]} mr-3`} />
                      <div className="flex-1">
                        <div className="flex justify-between">
                          <span className="text-sm font-medium text-gray-900 capitalize">
                            {item.role.replace('_', ' ')}
                          </span>
                          <span className="text-sm text-gray-500">
                            {item.count} ({percentage.toFixed(1)}%)
                          </span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2 mt-1">
                          <div
                            className={`h-2 rounded-full ${colors[index % colors.length]}`}
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  )
                })}
              </div>
            ) : (
              <div className="flex items-center justify-center h-full">
                <p className="text-gray-500">No role data available</p>
              </div>
            )}
          </div>
        </div>

        {/* Authentication Providers */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900 flex items-center">
              <BarChart3 className="h-5 w-5 mr-2" />
              Authentication Methods
            </h3>
          </div>
          <div className="h-64">
            {analytics?.authProviders && analytics.authProviders.length > 0 ? (
              <div className="space-y-4">
                {analytics.authProviders.map((item, index) => {
                  const total = analytics.authProviders.reduce((sum, provider) => sum + provider.count, 0)
                  const percentage = total > 0 ? (item.count / total) * 100 : 0
                  
                  return (
                    <div key={index} className="flex items-center justify-between">
                      <div className="flex items-center">
                        <span className="text-sm font-medium text-gray-900 capitalize">
                          {item.provider}
                        </span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-24 bg-gray-200 rounded-full h-2">
                          <div
                            className="h-2 bg-indigo-600 rounded-full"
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                        <span className="text-sm text-gray-500 w-16 text-right">
                          {item.count} ({percentage.toFixed(1)}%)
                        </span>
                      </div>
                    </div>
                  )
                })}
              </div>
            ) : (
              <div className="flex items-center justify-center h-full">
                <p className="text-gray-500">No authentication data available</p>
              </div>
            )}
          </div>
        </div>

        {/* Top Organizations */}
        {currentUser?.publicMetadata?.role === 'super_admin' && (
          <div className="bg-white shadow rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-900 flex items-center">
                <Building2 className="h-5 w-5 mr-2" />
                Top Organizations
              </h3>
            </div>
            <div className="h-64">
              {analytics?.topOrganizations && analytics.topOrganizations.length > 0 ? (
                <div className="space-y-3">
                  {analytics.topOrganizations.slice(0, 8).map((org, index) => {
                    const maxUsers = Math.max(...analytics.topOrganizations.map(o => o.users))
                    const percentage = maxUsers > 0 ? (org.users / maxUsers) * 100 : 0
                    
                    return (
                      <div key={index} className="flex items-center justify-between">
                        <div className="flex items-center">
                          <span className="text-sm font-medium text-gray-900 truncate max-w-32">
                            {org.name}
                          </span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <div className="w-20 bg-gray-200 rounded-full h-2">
                            <div
                              className="h-2 bg-green-600 rounded-full"
                              style={{ width: `${percentage}%` }}
                            />
                          </div>
                          <span className="text-sm text-gray-500 w-8 text-right">
                            {org.users}
                          </span>
                        </div>
                      </div>
                    )
                  })}
                </div>
              ) : (
                <div className="flex items-center justify-center h-full">
                  <p className="text-gray-500">No organization data available</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Detailed Tables */}
      <div className="bg-white shadow rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Recent Activity Summary</h3>
        </div>
        <div className="px-6 py-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">Registration Summary</h4>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Today</span>
                  <span className="font-medium">
                    {analytics?.registrationTrends?.[analytics.registrationTrends.length - 1]?.count || 0}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">This Week</span>
                  <span className="font-medium">
                    {analytics?.registrationTrends?.slice(-7).reduce((sum, item) => sum + item.count, 0) || 0}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">This Month</span>
                  <span className="font-medium">
                    {analytics?.registrationTrends?.reduce((sum, item) => sum + item.count, 0) || 0}
                  </span>
                </div>
              </div>
            </div>
            
            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">User Distribution</h4>
              <div className="space-y-2">
                {analytics?.usersByRole?.map((role, index) => (
                  <div key={index} className="flex justify-between text-sm">
                    <span className="text-gray-600 capitalize">{role.role.replace('_', ' ')}</span>
                    <span className="font-medium">{role.count}</span>
                  </div>
                ))}
              </div>
            </div>
            
            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">Authentication Stats</h4>
              <div className="space-y-2">
                {analytics?.authProviders?.map((provider, index) => (
                  <div key={index} className="flex justify-between text-sm">
                    <span className="text-gray-600 capitalize">{provider.provider}</span>
                    <span className="font-medium">{provider.count}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
} 