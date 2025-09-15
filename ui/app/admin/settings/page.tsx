'use client'

import React, { useState, useEffect } from 'react'
import { useAuth } from '@/lib/auth'
import {
  Shield,
  Settings,
  Mail,
  Database,
  Key,
  Globe,
  Palette,
  Bell,
  Save,
  RotateCcw,
  Eye,
  EyeOff,
  Server,
  Users,
  BarChart3,
  Lock,
  Wifi,
  HardDrive,
  Activity,
  AlertTriangle,
  CheckCircle,
  Download,
  Upload
} from 'lucide-react'

interface SystemSettings {
  site: {
    name: string
    description: string
    url: string
    logo_url: string
    theme: string
    maintenance_mode: boolean
  }
  email: {
    smtp_server: string
    smtp_port: number
    smtp_username: string
    smtp_password: string
    from_email: string
    from_name: string
    template_theme: string
    email_verification_expiry: number
  }
  security: {
    jwt_secret_key: string
    session_secret: string
    password_min_length: number
    require_email_verification: boolean
    max_login_attempts: number
    session_timeout: number
    two_factor_enabled: boolean
    ip_whitelist: string[]
  }
  features: {
    registration_enabled: boolean
    google_auth_enabled: boolean
    email_notifications: boolean
    user_analytics: boolean
    story_generation_enabled: boolean
    image_generation_enabled: boolean
    public_stories: boolean
    character_sharing: boolean
  }
  api: {
    gemini_api_key: string
    rate_limit_per_minute: number
    max_story_length: number
    api_timeout: number
    max_concurrent_requests: number
    webhook_urls: string[]
  }
  database: {
    backup_enabled: boolean
    backup_frequency: string
    retention_days: number
    auto_cleanup: boolean
    max_size_gb: number
  }
  monitoring: {
    error_tracking: boolean
    performance_monitoring: boolean
    uptime_monitoring: boolean
    alert_email: string
    alert_thresholds: {
      cpu_usage: number
      memory_usage: number
      disk_usage: number
      response_time: number
    }
  }
  integrations: {
    slack_webhook: string
    discord_webhook: string
    analytics_id: string
    backup_provider: string
    cdn_enabled: boolean
  }
}

export default function AdminSettings() {
  const { user: currentUser } = useAuth()
  const [settings, setSettings] = useState<SystemSettings | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [activeTab, setActiveTab] = useState('site')
  const [showPasswords, setShowPasswords] = useState(false)
  const [showApiKeys, setShowApiKeys] = useState(false)
  const [systemStats, setSystemStats] = useState<any>(null)
  const [backupStatus, setBackupStatus] = useState<string>('idle')

  useEffect(() => {
    if (currentUser) {
      fetchSettings()
      fetchSystemStats()
    }
  }, [currentUser])

  const fetchSettings = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/auth/admin/settings', {
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        }
      })

      if (response.ok) {
        const data = await response.json()
        setSettings({
          ...data,
          // Ensure all sections exist with defaults
          database: data.database || {
            backup_enabled: false,
            backup_frequency: 'daily',
            retention_days: 30,
            auto_cleanup: true,
            max_size_gb: 10
          },
          monitoring: data.monitoring || {
            error_tracking: true,
            performance_monitoring: true,
            uptime_monitoring: true,
            alert_email: '',
            alert_thresholds: {
              cpu_usage: 80,
              memory_usage: 85,
              disk_usage: 90,
              response_time: 5000
            }
          },
          integrations: data.integrations || {
            slack_webhook: '',
            discord_webhook: '',
            analytics_id: '',
            backup_provider: 'local',
            cdn_enabled: false
          }
        })
      } else if (response.status === 401) {
        console.error('Authentication required for admin settings')
      }
    } catch (error) {
      console.error('Failed to fetch settings:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchSystemStats = async () => {
    try {
      const response = await fetch('/api/auth/admin/system-stats', {
        credentials: 'include'
      })
      if (response.ok) {
        const stats = await response.json()
        setSystemStats(stats)
      }
    } catch (error) {
      console.error('Failed to fetch system stats:', error)
    }
  }

  const saveSettings = async () => {
    if (!settings) return

    setSaving(true)
    try {
      const response = await fetch('/api/auth/admin/settings', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(settings)
      })

      if (response.ok) {
        await fetchSettings() // Refresh to get updated values
      }
    } catch (error) {
      console.error('Failed to save settings:', error)
    } finally {
      setSaving(false)
    }
  }

  const updateSetting = (section: keyof SystemSettings, key: string, value: any) => {
    if (!settings) return

    setSettings(prev => ({
      ...prev!,
      [section]: {
        ...prev![section],
        [key]: value
      }
    }))
  }

  const exportSettings = () => {
    if (!settings) return
    
    const dataStr = JSON.stringify(settings, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `karigor-settings-${new Date().toISOString().split('T')[0]}.json`
    link.click()
  }

  const importSettings = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const imported = JSON.parse(e.target?.result as string)
        setSettings(imported)
      } catch (error) {
        console.error('Failed to import settings:', error)
      }
    }
    reader.readAsText(file)
  }

  const tabs = [
    { id: 'site', label: 'Site Configuration', icon: Globe, category: 'Basic' },
    { id: 'email', label: 'Email Settings', icon: Mail, category: 'Basic' },
    { id: 'security', label: 'Security', icon: Shield, category: 'Security' },
    { id: 'features', label: 'Features', icon: Settings, category: 'Features' },
    { id: 'api', label: 'API Settings', icon: Key, category: 'API' },
    { id: 'database', label: 'Database', icon: HardDrive, category: 'System' },
    { id: 'monitoring', label: 'Monitoring', icon: Activity, category: 'System' },
    { id: 'integrations', label: 'Integrations', icon: Wifi, category: 'Advanced' }
  ]

  const categories = [
    { id: 'Basic', color: 'blue' },
    { id: 'Security', color: 'red' },
    { id: 'Features', color: 'green' },
    { id: 'API', color: 'purple' },
    { id: 'System', color: 'orange' },
    { id: 'Advanced', color: 'gray' }
  ]

  if (!currentUser) {
    return (
      <div className="text-center py-12">
        <Lock className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">Authentication Required</h3>
        <p className="mt-1 text-sm text-gray-500">
          Please log in to access admin settings.
        </p>
      </div>
    )
  }

  if (currentUser?.role !== 'super_admin') {
    return (
      <div className="text-center py-12">
        <Shield className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">Access Denied</h3>
        <p className="mt-1 text-sm text-gray-500">
          Only super administrators can access system settings.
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
      <div className="flex flex-col lg:flex-row lg:items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">System Administration</h1>
          <p className="mt-1 text-sm text-gray-600">
            Configure system-wide settings and monitor platform health
          </p>
        </div>
        <div className="flex space-x-3 mt-4 lg:mt-0">
          <input
            type="file"
            id="import-settings"
            accept=".json"
            onChange={importSettings}
            className="hidden"
          />
          <button
            onClick={() => document.getElementById('import-settings')?.click()}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            <Upload className="h-4 w-4 mr-2" />
            Import
          </button>
          <button
            onClick={exportSettings}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            <Download className="h-4 w-4 mr-2" />
            Export
          </button>
          <button
            onClick={fetchSettings}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            <RotateCcw className="h-4 w-4 mr-2" />
            Reset
          </button>
          <button
            onClick={saveSettings}
            disabled={saving}
            className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50"
          >
            <Save className="h-4 w-4 mr-2" />
            {saving ? 'Saving...' : 'Save All'}
          </button>
        </div>
      </div>

      {/* System Status Overview */}
      {systemStats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white p-4 rounded-lg shadow border-l-4 border-green-500">
            <div className="flex items-center">
              <CheckCircle className="h-8 w-8 text-green-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">System Status</p>
                <p className="text-lg font-semibold text-gray-900">Online</p>
              </div>
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="flex items-center">
              <Users className="h-8 w-8 text-blue-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Total Users</p>
                <p className="text-lg font-semibold text-gray-900">{systemStats.totalUsers || 0}</p>
              </div>
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="flex items-center">
              <Activity className="h-8 w-8 text-purple-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Stories Generated</p>
                <p className="text-lg font-semibold text-gray-900">{systemStats.storiesGenerated || 0}</p>
              </div>
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="flex items-center">
              <Server className="h-8 w-8 text-orange-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Uptime</p>
                <p className="text-lg font-semibold text-gray-900">{systemStats.uptime || '24h'}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Category Filter */}
      <div className="flex space-x-2 mb-6 overflow-x-auto pb-2">
        {categories.map((category) => (
          <div
            key={category.id}
            className={`px-4 py-2 rounded-full text-sm font-medium bg-${category.color}-100 text-${category.color}-800 whitespace-nowrap`}
          >
            {category.id}
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-1 border-b-2 font-medium text-sm flex items-center space-x-2 whitespace-nowrap ${
                activeTab === tab.id
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="h-4 w-4" />
              <span>{tab.label}</span>
            </button>
          ))}
        </nav>
      </div>

      {settings && (
        <div className="bg-white shadow rounded-lg">
          <div className="px-6 py-6">
            {/* Site Configuration */}
            {activeTab === 'site' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">Site Configuration</h3>
                  <span className="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded-full">Basic</span>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Site Name
                    </label>
                    <input
                      type="text"
                      value={settings.site.name}
                      onChange={(e) => updateSetting('site', 'name', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Site URL
                    </label>
                    <input
                      type="url"
                      value={settings.site.url}
                      onChange={(e) => updateSetting('site', 'url', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Description
                    </label>
                    <textarea
                      value={settings.site.description}
                      onChange={(e) => updateSetting('site', 'description', e.target.value)}
                      rows={3}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Logo URL
                    </label>
                    <input
                      type="url"
                      value={settings.site.logo_url}
                      onChange={(e) => updateSetting('site', 'logo_url', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Theme
                    </label>
                    <select
                      value={settings.site.theme || 'default'}
                      onChange={(e) => updateSetting('site', 'theme', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    >
                      <option value="default">Default</option>
                      <option value="dark">Dark</option>
                      <option value="light">Light</option>
                      <option value="blue">Blue</option>
                    </select>
                  </div>
                  <div className="md:col-span-2">
                    <div className="flex items-center">
                      <input
                        type="checkbox"
                        id="maintenance-mode"
                        checked={settings.site.maintenance_mode || false}
                        onChange={(e) => updateSetting('site', 'maintenance_mode', e.target.checked)}
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                      />
                      <label htmlFor="maintenance-mode" className="ml-2 block text-sm text-gray-900">
                        Enable maintenance mode (disables public access)
                      </label>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Email Settings */}
            {activeTab === 'email' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">Email Settings</h3>
                  <button
                    onClick={() => setShowPasswords(!showPasswords)}
                    className="text-sm text-indigo-600 hover:text-indigo-500 flex items-center"
                  >
                    {showPasswords ? <EyeOff className="h-4 w-4 mr-1" /> : <Eye className="h-4 w-4 mr-1" />}
                    {showPasswords ? 'Hide' : 'Show'} Passwords
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      SMTP Server
                    </label>
                    <input
                      type="text"
                      value={settings.email.smtp_server}
                      onChange={(e) => updateSetting('email', 'smtp_server', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      SMTP Port
                    </label>
                    <input
                      type="number"
                      value={settings.email.smtp_port}
                      onChange={(e) => updateSetting('email', 'smtp_port', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      SMTP Username
                    </label>
                    <input
                      type="text"
                      value={settings.email.smtp_username}
                      onChange={(e) => updateSetting('email', 'smtp_username', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      SMTP Password
                    </label>
                    <input
                      type={showPasswords ? "text" : "password"}
                      value={settings.email.smtp_password}
                      onChange={(e) => updateSetting('email', 'smtp_password', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      From Email
                    </label>
                    <input
                      type="email"
                      value={settings.email.from_email}
                      onChange={(e) => updateSetting('email', 'from_email', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      From Name
                    </label>
                    <input
                      type="text"
                      value={settings.email.from_name}
                      onChange={(e) => updateSetting('email', 'from_name', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Security Settings */}
            {activeTab === 'security' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">Security Settings</h3>
                  <button
                    onClick={() => setShowPasswords(!showPasswords)}
                    className="text-sm text-indigo-600 hover:text-indigo-500 flex items-center"
                  >
                    {showPasswords ? <EyeOff className="h-4 w-4 mr-1" /> : <Eye className="h-4 w-4 mr-1" />}
                    {showPasswords ? 'Hide' : 'Show'} Secrets
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      JWT Secret Key
                    </label>
                    <input
                      type={showPasswords ? "text" : "password"}
                      value={settings.security.jwt_secret_key}
                      onChange={(e) => updateSetting('security', 'jwt_secret_key', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Session Secret
                    </label>
                    <input
                      type={showPasswords ? "text" : "password"}
                      value={settings.security.session_secret}
                      onChange={(e) => updateSetting('security', 'session_secret', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Minimum Password Length
                    </label>
                    <input
                      type="number"
                      min="6"
                      max="50"
                      value={settings.security.password_min_length}
                      onChange={(e) => updateSetting('security', 'password_min_length', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Max Login Attempts
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="10"
                      value={settings.security.max_login_attempts}
                      onChange={(e) => updateSetting('security', 'max_login_attempts', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div className="md:col-span-2">
                    <div className="flex items-center">
                      <input
                        type="checkbox"
                        id="email-verification"
                        checked={settings.security.require_email_verification}
                        onChange={(e) => updateSetting('security', 'require_email_verification', e.target.checked)}
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                      />
                      <label htmlFor="email-verification" className="ml-2 block text-sm text-gray-900">
                        Require email verification for new accounts
                      </label>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Features */}
            {activeTab === 'features' && (
              <div className="space-y-6">
                <h3 className="text-lg font-medium text-gray-900">Feature Settings</h3>
                <div className="space-y-4">
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="registration-enabled"
                      checked={settings.features.registration_enabled}
                      onChange={(e) => updateSetting('features', 'registration_enabled', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="registration-enabled" className="ml-2 block text-sm text-gray-900">
                      Allow new user registration
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="google-auth"
                      checked={settings.features.google_auth_enabled}
                      onChange={(e) => updateSetting('features', 'google_auth_enabled', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="google-auth" className="ml-2 block text-sm text-gray-900">
                      Enable Google authentication
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="email-notifications"
                      checked={settings.features.email_notifications}
                      onChange={(e) => updateSetting('features', 'email_notifications', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="email-notifications" className="ml-2 block text-sm text-gray-900">
                      Send email notifications
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="user-analytics"
                      checked={settings.features.user_analytics}
                      onChange={(e) => updateSetting('features', 'user_analytics', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="user-analytics" className="ml-2 block text-sm text-gray-900">
                      Enable user analytics tracking
                    </label>
                  </div>
                </div>
              </div>
            )}

            {/* API Settings */}
            {activeTab === 'api' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">API Settings</h3>
                  <button
                    onClick={() => setShowApiKeys(!showApiKeys)}
                    className="text-sm text-indigo-600 hover:text-indigo-500 flex items-center"
                  >
                    {showApiKeys ? <EyeOff className="h-4 w-4 mr-1" /> : <Eye className="h-4 w-4 mr-1" />}
                    {showApiKeys ? 'Hide' : 'Show'} API Keys
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Gemini API Key
                    </label>
                    <input
                      type={showApiKeys ? "text" : "password"}
                      value={settings.api.gemini_api_key}
                      onChange={(e) => updateSetting('api', 'gemini_api_key', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Rate Limit (per minute)
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="1000"
                      value={settings.api.rate_limit_per_minute}
                      onChange={(e) => updateSetting('api', 'rate_limit_per_minute', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Max Story Length (characters)
                    </label>
                    <input
                      type="number"
                      min="100"
                      max="50000"
                      value={settings.api.max_story_length}
                      onChange={(e) => updateSetting('api', 'max_story_length', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Database Settings */}
            {activeTab === 'database' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">Database Management</h3>
                  <span className="px-2 py-1 text-xs font-medium bg-orange-100 text-orange-800 rounded-full">System</span>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="backup-enabled"
                      checked={settings.database?.backup_enabled || false}
                      onChange={(e) => updateSetting('database', 'backup_enabled', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="backup-enabled" className="ml-2 block text-sm text-gray-900">
                      Enable automatic backups
                    </label>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Backup Frequency
                    </label>
                    <select
                      value={settings.database?.backup_frequency || 'daily'}
                      onChange={(e) => updateSetting('database', 'backup_frequency', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    >
                      <option value="hourly">Hourly</option>
                      <option value="daily">Daily</option>
                      <option value="weekly">Weekly</option>
                      <option value="monthly">Monthly</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Retention Period (days)
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="365"
                      value={settings.database?.retention_days || 30}
                      onChange={(e) => updateSetting('database', 'retention_days', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Max Database Size (GB)
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="1000"
                      value={settings.database?.max_size_gb || 10}
                      onChange={(e) => updateSetting('database', 'max_size_gb', parseInt(e.target.value))}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Monitoring Settings */}
            {activeTab === 'monitoring' && (
              <div className="space-y-6">
                <h3 className="text-lg font-medium text-gray-900">Monitoring Settings</h3>
                <div className="space-y-4">
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="error-tracking"
                      checked={settings.monitoring.error_tracking}
                      onChange={(e) => updateSetting('monitoring', 'error_tracking', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="error-tracking" className="ml-2 block text-sm text-gray-900">
                      Enable error tracking
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="performance-monitoring"
                      checked={settings.monitoring.performance_monitoring}
                      onChange={(e) => updateSetting('monitoring', 'performance_monitoring', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="performance-monitoring" className="ml-2 block text-sm text-gray-900">
                      Enable performance monitoring
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="uptime-monitoring"
                      checked={settings.monitoring.uptime_monitoring}
                      onChange={(e) => updateSetting('monitoring', 'uptime_monitoring', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="uptime-monitoring" className="ml-2 block text-sm text-gray-900">
                      Enable uptime monitoring
                    </label>
                  </div>
                  <div>
                    <label htmlFor="alert-email" className="block text-sm font-medium text-gray-700 mb-2">
                      Alert Email Address
                    </label>
                    <input
                      type="email"
                      id="alert-email"
                      value={settings.monitoring.alert_email}
                      onChange={(e) => updateSetting('monitoring', 'alert_email', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="admin@example.com"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Integrations */}
            {activeTab === 'integrations' && (
              <div className="space-y-6">
                <h3 className="text-lg font-medium text-gray-900">Integration Settings</h3>
                <div className="space-y-4">
                  <div>
                    <label htmlFor="slack-webhook" className="block text-sm font-medium text-gray-700 mb-2">
                      Slack Webhook URL
                    </label>
                    <input
                      type="url"
                      id="slack-webhook"
                      value={settings.integrations.slack_webhook}
                      onChange={(e) => updateSetting('integrations', 'slack_webhook', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="https://hooks.slack.com/services/..."
                    />
                  </div>
                  <div>
                    <label htmlFor="discord-webhook" className="block text-sm font-medium text-gray-700 mb-2">
                      Discord Webhook URL
                    </label>
                    <input
                      type="url"
                      id="discord-webhook"
                      value={settings.integrations.discord_webhook}
                      onChange={(e) => updateSetting('integrations', 'discord_webhook', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="https://discord.com/api/webhooks/..."
                    />
                  </div>
                  <div>
                    <label htmlFor="analytics-id" className="block text-sm font-medium text-gray-700 mb-2">
                      Analytics ID
                    </label>
                    <input
                      type="text"
                      id="analytics-id"
                      value={settings.integrations.analytics_id}
                      onChange={(e) => updateSetting('integrations', 'analytics_id', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="GA-XXXXXXXXX-X"
                    />
                  </div>
                  <div>
                    <label htmlFor="backup-provider" className="block text-sm font-medium text-gray-700 mb-2">
                      Backup Provider
                    </label>
                    <select
                      id="backup-provider"
                      value={settings.integrations.backup_provider}
                      onChange={(e) => updateSetting('integrations', 'backup_provider', e.target.value)}
                      className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-indigo-500 focus:border-indigo-500"
                    >
                      <option value="local">Local Storage</option>
                      <option value="s3">Amazon S3</option>
                      <option value="gcs">Google Cloud Storage</option>
                      <option value="azure">Azure Blob Storage</option>
                    </select>
                  </div>
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="cdn-enabled"
                      checked={settings.integrations.cdn_enabled}
                      onChange={(e) => updateSetting('integrations', 'cdn_enabled', e.target.checked)}
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="cdn-enabled" className="ml-2 block text-sm text-gray-900">
                      Enable CDN
                    </label>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
} 