'use client'

// Simple API utility without authentication (for disabled auth mode)
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001'

export class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
    public endpoint: string
  ) {
    super(`API Error ${status}: ${detail}`)
    this.name = 'ApiError'
  }
}

// Simple API call function without authentication
export async function apiCall(endpoint: string, options: RequestInit = {}) {
  try {
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    console.log('📡 API Request (No Auth):', {
      url: `${API_BASE}${endpoint}`,
      method: options.method || 'GET'
    })

    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    })

    console.log('📨 API Response:', {
      status: response.status,
      statusText: response.statusText,
      ok: response.ok
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      console.error('❌ API Error Details:', {
        status: response.status,
        errorData,
        endpoint
      })
      throw new ApiError(response.status, errorData.detail || response.statusText, endpoint)
    }

    return response.json()
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }
    console.error('💥 API call failed:', {
      error: error instanceof Error ? error.message : String(error),
      endpoint
    })
    throw new Error(`Failed to call ${endpoint}: ${error instanceof Error ? error.message : String(error)}`)
  }
}

// Convenience functions for common HTTP methods
export const api = {
  get: (endpoint: string) => apiCall(endpoint),
  post: (endpoint: string, data?: any) => apiCall(endpoint, {
    method: 'POST',
    body: data ? JSON.stringify(data) : undefined
  }),
  put: (endpoint: string, data?: any) => apiCall(endpoint, {
    method: 'PUT',
    body: data ? JSON.stringify(data) : undefined
  }),
  delete: (endpoint: string) => apiCall(endpoint, { method: 'DELETE' })
}