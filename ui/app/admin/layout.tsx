'use client'

import React from 'react'
import { useClerkApi } from '@/lib/clerk-utils'
import { ClerkProtectedRoute } from '@/components/ClerkProtectedRoute'
import { AdminNotificationBadge } from '@/components/AdminNotificationBadge'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import * as Icons from 'lucide-react'

interface AdminLayoutProps {
  children: React.ReactNode
}

export default function AdminLayout({ children }: AdminLayoutProps) {
  return (
    <ClerkProtectedRoute requireRole="organization_user" requireApproval={true}>
      <AdminLayoutContent>{children}</AdminLayoutContent>
    </ClerkProtectedRoute>
  )
}

function AdminLayoutContent({ children }: AdminLayoutProps) {
  const { user } = useClerkApi()
  const pathname = usePathname()

  const isActive = (path: string) => pathname?.startsWith(path)

  const navigationItems = [
    {
      name: 'Dashboard',
      href: '/admin',
      icon: Icons.Home,
      roles: ['organization_user', 'super_admin']
    },
    {
      name: 'User Management',
      href: '/admin/users',
      icon: Icons.Users,
      roles: ['organization_user', 'super_admin']
    },
    {
      name: 'Organizations',
      href: '/admin/organizations',
      icon: Icons.Building2,
      roles: ['super_admin']
    },
    {
      name: 'Analytics',
      href: '/admin/analytics',
      icon: Icons.BarChart3,
      roles: ['organization_user', 'super_admin']
    },
    {
      name: 'Permissions',
      href: '/admin/permissions',
      icon: Icons.Shield,
      roles: ['super_admin']
    },
    {
      name: 'Audit Logs',
      href: '/admin/audit',
      icon: Icons.FileText,
      roles: ['super_admin']
    },
    {
      name: 'System Settings',
      href: '/admin/settings',
      icon: Icons.Settings,
      roles: ['super_admin']
    }
  ]

  const userRole = user?.role || 'general_user'
  const filteredNavigation = navigationItems.filter(item => 
    item.roles.includes(userRole)
  )

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <Icons.Shield className="h-8 w-8 text-indigo-600 mr-3" />
              <h1 className="text-xl font-semibold text-gray-900">
                KarigorAI Admin Panel
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              {/* Admin Notification Badge */}
              <AdminNotificationBadge />
              
              <div className="text-sm text-gray-500">
                {user?.role === 'super_admin' && (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    <Icons.UserCheck className="w-3 h-3 mr-1" />
                    Super Admin
                  </span>
                )}
                {user?.role === 'organization_user' && (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                    <Icons.Building2 className="w-3 h-3 mr-1" />
                    Organization Admin
                  </span>
                )}
              </div>
              <Link
                href="/profile"
                className="text-sm text-gray-700 hover:text-gray-900"
              >
                {user?.full_name || user?.email}
              </Link>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <nav className="w-64 bg-white shadow-sm h-screen sticky top-0">
          <div className="p-6">
            <div className="space-y-1">
              {filteredNavigation.map((item) => {
                const Icon = item.icon
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    className={`
                      group flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors
                      ${isActive(item.href)
                        ? 'bg-indigo-100 text-indigo-700'
                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                      }
                    `}
                  >
                    <Icon
                      className={`
                        flex-shrink-0 h-5 w-5 mr-3
                        ${isActive(item.href)
                          ? 'text-indigo-500'
                          : 'text-gray-400 group-hover:text-gray-500'
                        }
                      `}
                    />
                    {item.name}
                  </Link>
                )
              })}
            </div>
          </div>
        </nav>

        {/* Main content */}
        <main className="flex-1 p-8">
          {children}
        </main>
      </div>
    </div>
  )
} 