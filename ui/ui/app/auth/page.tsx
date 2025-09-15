"use client"

import React from 'react'
import { SignIn, SignUp, useUser } from '@clerk/nextjs'
import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { CheckCircle2, Clock, AlertCircle } from 'lucide-react'

export default function ClerkAuthPage() {
  const { user, isSignedIn } = useUser()
  const router = useRouter()
  const [mode, setMode] = useState<'sign-in' | 'sign-up'>('sign-in')

  // Redirect if already signed in
  React.useEffect(() => {
    if (isSignedIn && user) {
      // Check if user is approved
      const isApproved = user.publicMetadata?.is_approved as boolean
      if (isApproved) {
        router.push('/generate')
      }
    }
  }, [isSignedIn, user, router])

  // Show approval status if signed in but not approved
  if (isSignedIn && user) {
    const isApproved = user.publicMetadata?.is_approved as boolean
    const userRole = user.publicMetadata?.role as string || 'general_user'
    
    if (!isApproved) {
      return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/30 to-gold/5 flex items-center justify-center p-4">
          <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/30 p-8 max-w-md w-full text-center">
            <div className="mb-6">
              <Clock className="w-16 h-16 mx-auto text-yellow-500 mb-4" />
              <h1 className="text-2xl font-bold text-gray-900 mb-2">Account Pending Approval</h1>
              <p className="text-gray-600">
                Your account has been created successfully and is currently pending approval from our administrators.
              </p>
            </div>
            
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
              <div className="flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                <div className="text-sm text-yellow-800">
                  <p className="font-medium mb-1">What happens next?</p>
                  <ul className="text-left space-y-1">
                    <li>• An administrator will review your account</li>
                    <li>• You'll receive an email once approved</li>
                    <li>• This usually takes 1-2 business days</li>
                  </ul>
                </div>
              </div>
            </div>

            <div className="text-sm text-gray-500 space-y-2">
              <p><strong>Email:</strong> {user.primaryEmailAddress?.emailAddress}</p>
              <p><strong>Role:</strong> {userRole.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</p>
              <p><strong>Status:</strong> Pending Approval</p>
            </div>
            
            <div className="mt-6 pt-6 border-t border-gray-200">
              <p className="text-xs text-gray-500">
                Need help? Contact support at{' '}
                <a href="mailto:support@karigorai.com" className="text-blue-600 hover:underline">
                  support@karigorai.com
                </a>
              </p>
            </div>
          </div>
        </div>
      )
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/30 to-gold/5">
      {/* Header */}
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">K</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">KarigorAI</h1>
              <p className="text-sm text-gray-600">AI-Powered Storytelling</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 pb-8">
        <div className="max-w-md mx-auto">
          
          {/* Mode Toggle */}
          <div className="bg-white/50 backdrop-blur-sm rounded-lg p-1 mb-8 flex">
            <button
              onClick={() => setMode('sign-in')}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
                mode === 'sign-in'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Sign In
            </button>
            <button
              onClick={() => setMode('sign-up')}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
                mode === 'sign-up'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Sign Up
            </button>
          </div>

          {/* Auth Component */}
          <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/30 p-6">
            {mode === 'sign-in' ? (
              <SignIn 
                appearance={{
                  elements: {
                    rootBox: "w-full",
                    card: "shadow-none bg-transparent",
                    headerTitle: "text-xl font-bold text-gray-900",
                    headerSubtitle: "text-gray-600",
                    socialButtonsBlockButton: "border border-gray-300 hover:bg-gray-50",
                    formFieldInput: "border border-gray-300 rounded-lg px-3 py-2",
                    formButtonPrimary: "bg-blue-600 hover:bg-blue-700 text-white rounded-lg py-2 px-4",
                    footerActionLink: "text-blue-600 hover:text-blue-700"
                  }
                }}
                redirectUrl="/generate"
                afterSignInUrl="/generate"
              />
            ) : (
              <SignUp 
                appearance={{
                  elements: {
                    rootBox: "w-full",
                    card: "shadow-none bg-transparent",
                    headerTitle: "text-xl font-bold text-gray-900",
                    headerSubtitle: "text-gray-600",
                    socialButtonsBlockButton: "border border-gray-300 hover:bg-gray-50",
                    formFieldInput: "border border-gray-300 rounded-lg px-3 py-2",
                    formButtonPrimary: "bg-blue-600 hover:bg-blue-700 text-white rounded-lg py-2 px-4",
                    footerActionLink: "text-blue-600 hover:text-blue-700"
                  }
                }}
                redirectUrl="/auth"
                afterSignUpUrl="/auth"
              />
            )}
          </div>

          {/* Manual Approval Notice */}
          <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-start gap-3">
              <CheckCircle2 className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
              <div className="text-sm text-blue-800">
                <p className="font-medium mb-1">Manual Approval Required</p>
                <p>
                  New accounts require administrator approval before accessing the platform. 
                  You'll receive an email notification once your account is approved.
                </p>
              </div>
            </div>
          </div>

          {/* Features Preview */}
          <div className="mt-8 space-y-4">
            <h3 className="text-lg font-semibold text-gray-900 text-center">What you'll get access to:</h3>
            <div className="grid grid-cols-1 gap-3">
              <div className="flex items-center gap-3 p-3 bg-white/50 rounded-lg">
                <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                  <span className="text-purple-600 text-sm">📚</span>
                </div>
                <div>
                  <p className="font-medium text-gray-900">Character-based Stories</p>
                  <p className="text-sm text-gray-600">Generate stories with beloved characters like Himu</p>
                </div>
              </div>
              <div className="flex items-center gap-3 p-3 bg-white/50 rounded-lg">
                <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center">
                  <span className="text-green-600 text-sm">🎨</span>
                </div>
                <div>
                  <p className="font-medium text-gray-900">Image Prompts</p>
                  <p className="text-sm text-gray-600">AI-generated prompts for story visualization</p>
                </div>
              </div>
              <div className="flex items-center gap-3 p-3 bg-white/50 rounded-lg">
                <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                  <span className="text-blue-600 text-sm">📊</span>
                </div>
                <div>
                  <p className="font-medium text-gray-900">Story History</p>
                  <p className="text-sm text-gray-600">Save and manage your generated stories</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}