'use client'

import React, { ReactNode, useEffect, useState } from 'react'
import { useAuth, useUser } from '@clerk/nextjs'
import { RedirectToSignIn } from '@clerk/nextjs'
import { useRouter, usePathname } from 'next/navigation'
import LoadingSpinner from './LoadingSpinner'
import ErrorBoundary from './ErrorBoundary'
import Link from 'next/link'
import { Shield, Lock, ArrowRight, User, AlertTriangle } from 'lucide-react'

interface ClerkProtectedRouteProps {
  children: ReactNode
  fallback?: ReactNode
  requireRole?: 'general_user' | 'organization_user' | 'super_admin'
  requireApproval?: boolean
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

export function ClerkProtectedRoute({ 
  children, 
  fallback, 
  requireRole,
  requireApproval = true 
}: ClerkProtectedRouteProps) {
  const { isSignedIn, isLoaded } = useAuth()
  const { user, isLoaded: userLoaded } = useUser()
  const router = useRouter()
  const pathname = usePathname()
  const [authError, setAuthError] = useState<string | null>(null)

  // Monitor for authentication errors
  useEffect(() => {
    let timeoutId: NodeJS.Timeout
    
    // If authentication is taking too long, show an error
    if (!isLoaded || !userLoaded) {
      timeoutId = setTimeout(() => {
        if (!isLoaded || !userLoaded) {
          setAuthError('Authentication is taking longer than expected. Please refresh the page or try again.')
        }
      }, 10000) // 10 second timeout
    } else {
      setAuthError(null)
    }

    return () => {
      if (timeoutId) clearTimeout(timeoutId)
    }
  }, [isLoaded, userLoaded])

  // Show auth error if authentication is failing
  if (authError) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-red-50 to-orange-100">
        <div className="bg-white rounded-xl shadow-xl p-8 max-w-md mx-auto text-center">
          <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <AlertTriangle className="w-10 h-10 text-red-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Authentication Error</h2>
          <p className="text-gray-600 mb-6">{authError}</p>
          <div className="space-y-3">
            <button 
              onClick={() => window.location.reload()}
              className="w-full inline-flex items-center justify-center px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors font-medium"
            >
              <ArrowRight className="ml-2 w-4 h-4" />
              Refresh Page
            </button>
            <Link 
              href="/" 
              className="w-full inline-flex items-center justify-center px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
            >
              Back to Homepage
            </Link>
          </div>
        </div>
      </div>
    )
  }

  // Show loading spinner while Clerk is loading
  if (!isLoaded || !userLoaded) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="text-center">
          <LoadingSpinner />
          <p className="mt-4 text-gray-600">Checking authentication...</p>
        </div>
      </div>
    )
  }

  // Redirect to sign in if not authenticated
  if (!isSignedIn) {
    // Use Next.js router to get the correct current URL without causing redirect loops
    const redirectUrl = typeof window !== 'undefined' ? window.location.origin + pathname : pathname
    return fallback || <RedirectToSignIn redirectUrl={redirectUrl} />
  }

  // Get user role from Clerk user metadata
  const userRole = user?.publicMetadata?.role as string || 'general_user'
  const isApproved = user?.publicMetadata?.is_approved as boolean ?? false
  const isActive = user?.publicMetadata?.is_active as boolean ?? true

  // Check role requirements with hierarchy
  if (requireRole && !hasRequiredRole(userRole, requireRole)) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-yellow-50 to-orange-100">
        <div className="bg-white rounded-xl shadow-xl p-8 max-w-md mx-auto text-center">
          <div className="w-20 h-20 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <User className="w-10 h-10 text-yellow-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Access Restricted</h2>
          <p className="text-gray-600 mb-6">
            This feature requires {requireRole.replace('_', ' ')} privileges or higher. Your current role is {userRole.replace('_', ' ')}.
          </p>
          <Link 
            href="/" 
            className="w-full inline-flex items-center justify-center px-6 py-3 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 transition-colors font-medium"
          >
            Back to Homepage
          </Link>
        </div>
      </div>
    )
  }

  // Check approval requirements (bypass for super_admin)
  if (requireApproval && !isApproved && userRole !== 'super_admin') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-purple-50 to-pink-100">
        <div className="bg-white rounded-xl shadow-2xl p-8 max-w-2xl mx-auto text-center border border-purple-100">
          {/* Header */}
          <div className="w-24 h-24 bg-gradient-to-br from-blue-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-6 shadow-lg">
            <Shield className="w-12 h-12 text-blue-600" />
          </div>
          
          <h1 className="text-3xl font-bold text-gray-900 mb-4">Account Under Review</h1>
          <p className="text-lg text-gray-600 mb-8 max-w-lg mx-auto">
            Thank you for joining KarigorAI! Your account is currently being reviewed by our team for security and quality assurance.
          </p>

          {/* Status Card */}
          <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl p-6 mb-8 border border-blue-100">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Account Information</h3>
                <div className="space-y-2 text-sm text-gray-600">
                  <div className="flex justify-between">
                    <span>Email:</span>
                    <span className="font-medium">{user?.emailAddresses?.[0]?.emailAddress}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Registration Date:</span>
                    <span className="font-medium">
                      {user?.createdAt ? new Date(user.createdAt).toLocaleDateString() : 'N/A'}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>Account Role:</span>
                    <span className="font-medium capitalize">{userRole.replace('_', ' ')}</span>
                  </div>
                </div>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Approval Status</h3>
                <div className="space-y-2 text-sm text-gray-600">
                  <div className="flex justify-between">
                    <span>Status:</span>
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                      Pending Review
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>Expected Timeline:</span>
                    <span className="font-medium text-blue-600">24-48 hours</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Account Status:</span>
                    <span className="font-medium">{isActive ? 'Active' : 'Inactive'}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* What Happens Next */}
          <div className="bg-white rounded-lg border border-gray-200 p-6 mb-8 text-left">
            <h3 className="font-semibold text-gray-900 mb-4 text-center">What happens next?</h3>
            <div className="space-y-4">
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-xs font-bold text-blue-600">1</span>
                </div>
                <div className="flex-1">
                  <p className="text-sm text-gray-700">
                    <strong>Review Process:</strong> Our team will verify your account information and ensure it meets our community guidelines.
                  </p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-xs font-bold text-blue-600">2</span>
                </div>
                <div className="flex-1">
                  <p className="text-sm text-gray-700">
                    <strong>Notification:</strong> You'll receive an email notification once your account has been approved.
                  </p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-xs font-bold text-blue-600">3</span>
                </div>
                <div className="flex-1">
                  <p className="text-sm text-gray-700">
                    <strong>Full Access:</strong> Once approved, you'll have complete access to all KarigorAI features and content generation tools.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Help & Support */}
          <div className="bg-gray-50 rounded-lg p-4 mb-6">
            <h3 className="font-medium text-gray-900 mb-2">Need Help?</h3>
            <p className="text-sm text-gray-600 mb-3">
              If you have questions about the approval process or need immediate assistance:
            </p>
            <div className="flex flex-col sm:flex-row gap-3 justify-center">
              <a
                href="mailto:support@karigorai.com"
                className="inline-flex items-center px-4 py-2 text-sm font-medium text-blue-700 bg-blue-100 rounded-lg hover:bg-blue-200 transition-colors"
              >
                Contact Support
              </a>
              <a
                href="/help"
                className="inline-flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
              >
                View Help Center
              </a>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link 
              href="/profile" 
              className="inline-flex items-center justify-center px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 font-medium shadow-lg"
            >
              <User className="w-4 h-4 mr-2" />
              View Profile
            </Link>
            <button
              onClick={() => window.location.reload()}
              className="inline-flex items-center justify-center px-6 py-3 bg-white text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors font-medium"
            >
              Refresh Status
            </button>
          </div>

          {/* Footer Note */}
          <div className="mt-8 pt-6 border-t border-gray-200">
            <p className="text-xs text-gray-500">
              Approval typically takes 24-48 hours during business days. 
              Thank you for your patience as we maintain the quality and security of our platform.
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Render protected content with error boundary
  return (
    <ErrorBoundary
      fallback={
        <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-red-50 to-orange-100">
          <div className="bg-white rounded-xl shadow-xl p-8 max-w-md mx-auto text-center">
            <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <AlertTriangle className="w-10 h-10 text-red-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Application Error</h2>
            <p className="text-gray-600 mb-6">
              Something went wrong while loading this protected content. Please try refreshing the page.
            </p>
            <div className="space-y-3">
              <button 
                onClick={() => window.location.reload()}
                className="w-full inline-flex items-center justify-center px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors font-medium"
              >
                Refresh Page
              </button>
              <Link 
                href="/" 
                className="w-full inline-flex items-center justify-center px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
              >
                Back to Homepage
              </Link>
            </div>
          </div>
        </div>
      }
    >
      {children}
    </ErrorBoundary>
  )
}

// Higher-order component for page-level protection
export function withClerkAuth<P extends object>(
  Component: React.ComponentType<P>,
  options?: {
    requireRole?: 'general_user' | 'organization_user' | 'super_admin'
    requireApproval?: boolean
  }
) {
  return function ClerkAuthenticatedComponent(props: P) {
    return (
      <ClerkProtectedRoute {...options}>
        <Component {...props} />
      </ClerkProtectedRoute>
    )
  }
}