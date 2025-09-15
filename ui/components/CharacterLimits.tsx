'use client'

import React, { useState, useEffect } from 'react'
import { useClerkApi } from '@/lib/clerk-utils'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  Users, 
  Shield, 
  Crown, 
  AlertTriangle, 
  CheckCircle, 
  Clock,
  RefreshCw
} from 'lucide-react'

interface CharacterLimits {
  current_count: number
  limit: number
  role: string
  is_unlimited: boolean
  reset_date?: string
  organization?: string
}

interface CharacterLimitsProps {
  onLimitsChange?: (limits: CharacterLimits) => void
}

// Custom hook to use character limits
export function useCharacterLimits() {
  const { apiCall, isAuthenticated, user } = useClerkApi()
  const [limits, setLimits] = useState<CharacterLimits | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')

  const fetchCharacterLimits = async () => {
    try {
      setLoading(true)
      setError('')
      
      const response = await apiCall('/api/character-limits', {
        method: 'GET'
      })

      if (response.ok) {
        const data = await response.json()
        setLimits(data.limits)
      } else {
        const errorData = await response.json()
        setError(errorData.detail || 'Failed to fetch character limits')
      }
    } catch (err) {
      console.error('Error fetching character limits:', err)
      setError('Network error. Please check your connection.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (!isAuthenticated || !user) {
      setLoading(false)
      return
    }

    fetchCharacterLimits()
  }, [isAuthenticated, user])

  const canCreate = limits ? !limits.is_unlimited ? limits.current_count < limits.limit : true : false
  const isAtLimit = limits ? !limits.is_unlimited ? limits.current_count >= limits.limit : false : false

  return {
    limits,
    loading,
    error,
    canCreate,
    isAtLimit,
    refetch: fetchCharacterLimits
  }
}

function CharacterLimits({ onLimitsChange }: CharacterLimitsProps) {
  const { limits, loading, error, refetch: fetchCharacterLimits } = useCharacterLimits()

  useEffect(() => {
    if (limits) {
      onLimitsChange?.(limits)
    }
  }, [limits, onLimitsChange])

  const getProgressColor = (current: number, limit: number) => {
    const percentage = (current / limit) * 100
    if (percentage >= 90) return 'bg-red-500'
    if (percentage >= 70) return 'bg-yellow-500'
    return 'bg-green-500'
  }

  const getRoleIcon = (role: string) => {
    switch (role) {
      case 'super_admin':
        return <Crown className="h-4 w-4 text-purple-600" />
      case 'organization_user':
        return <Shield className="h-4 w-4 text-blue-600" />
      default:
        return <Users className="h-4 w-4 text-gray-600" />
    }
  }

  const getRoleBadge = (role: string) => {
    const badges = {
      general_user: 'bg-gray-100 text-gray-800',
      organization_user: 'bg-blue-100 text-blue-800',
      super_admin: 'bg-purple-100 text-purple-800'
    }
    return badges[role as keyof typeof badges] || badges.general_user
  }

  if (!isAuthenticated || !user) {
    return null
  }

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="h-5 w-5" />
            Character Creation Limits
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center py-8">
            <RefreshCw className="h-6 w-6 animate-spin text-gray-400" />
            <span className="ml-2 text-gray-600">Loading limits...</span>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="h-5 w-5" />
            Character Creation Limits
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Alert variant="destructive">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              {error}
              <Button
                variant="outline"
                size="sm"
                onClick={fetchCharacterLimits}
                className="ml-2"
              >
                <RefreshCw className="h-3 w-3 mr-1" />
                Retry
              </Button>
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    )
  }

  if (!limits) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="h-5 w-5" />
            Character Creation Limits
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              No character limits data available.
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    )
  }

  const usagePercentage = limits.is_unlimited ? 0 : (limits.current_count / limits.limit) * 100
  const remainingCharacters = limits.is_unlimited ? 'Unlimited' : limits.limit - limits.current_count

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {getRoleIcon(limits.role)}
            Character Creation Limits
          </div>
          <Badge className={getRoleBadge(limits.role)}>
            {limits.role.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
          </Badge>
        </CardTitle>
        <CardDescription>
          Your character creation usage and limits based on your account role
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {limits.is_unlimited ? (
          <div className="text-center py-6">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="h-8 w-8 text-green-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Unlimited Characters</h3>
            <p className="text-gray-600 mb-4">
              Your {limits.role.replace('_', ' ')} role provides unlimited character creation
            </p>
            <div className="bg-green-50 rounded-lg p-4">
              <p className="text-sm text-green-700">
                <strong>Characters Created:</strong> {limits.current_count}
              </p>
              {limits.organization && (
                <p className="text-sm text-green-700 mt-1">
                  <strong>Organization:</strong> {limits.organization}
                </p>
              )}
            </div>
          </div>
        ) : (
          <>
            {/* Usage Statistics */}
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-gray-700">Usage</span>
                <span className="text-sm text-gray-500">
                  {limits.current_count} of {limits.limit} used
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full transition-all duration-300 ${getProgressColor(limits.current_count, limits.limit)}`}
                  style={{ width: `${Math.min(usagePercentage, 100)}%` }}
                ></div>
              </div>
              <div className="flex justify-between items-center text-xs text-gray-500">
                <span>0</span>
                <span>{limits.limit}</span>
              </div>
            </div>

            {/* Status Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Characters Created</p>
                    <p className="text-2xl font-bold text-gray-900">{limits.current_count}</p>
                  </div>
                  <Users className="h-8 w-8 text-blue-500" />
                </div>
              </div>
              
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Remaining</p>
                    <p className="text-2xl font-bold text-gray-900">{remainingCharacters}</p>
                  </div>
                  <div className={`p-2 rounded-full ${
                    usagePercentage >= 90 ? 'bg-red-100' : 
                    usagePercentage >= 70 ? 'bg-yellow-100' : 'bg-green-100'
                  }`}>
                    {usagePercentage >= 90 ? 
                      <AlertTriangle className="h-4 w-4 text-red-600" /> :
                      <CheckCircle className="h-4 w-4 text-green-600" />
                    }
                  </div>
                </div>
              </div>
            </div>

            {/* Warnings and Info */}
            {usagePercentage >= 90 && (
              <Alert variant="destructive">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  <strong>Limit Almost Reached:</strong> You've used {usagePercentage.toFixed(0)}% of your character creation limit. 
                  Consider upgrading your account or contact an admin for more characters.
                </AlertDescription>
              </Alert>
            )}

            {usagePercentage >= 70 && usagePercentage < 90 && (
              <Alert>
                <Clock className="h-4 w-4" />
                <AlertDescription>
                  <strong>Approaching Limit:</strong> You've used {usagePercentage.toFixed(0)}% of your character creation limit.
                </AlertDescription>
              </Alert>
            )}

            {/* Additional Info */}
            <div className="bg-blue-50 rounded-lg p-4">
              <h4 className="font-medium text-blue-900 mb-2">Account Information</h4>
              <div className="space-y-1 text-sm text-blue-700">
                <p><strong>Role:</strong> {limits.role.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</p>
                {limits.organization && (
                  <p><strong>Organization:</strong> {limits.organization}</p>
                )}
                {limits.reset_date && (
                  <p><strong>Next Reset:</strong> {new Date(limits.reset_date).toLocaleDateString()}</p>
                )}
              </div>
            </div>
          </>
        )}

        {/* Refresh Button */}
        <div className="flex justify-end">
          <Button
            variant="outline"
            size="sm"
            onClick={fetchCharacterLimits}
            disabled={loading}
          >
            <RefreshCw className={`h-3 w-3 mr-1 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
export { CharacterLimits }
export default CharacterLimits
