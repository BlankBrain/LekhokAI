import React, { ReactNode } from 'react'
import { render, RenderOptions } from '@testing-library/react'
import { User, AuthState } from '@/lib/auth'

// Mock the useAuth hook
jest.mock('@/lib/auth', () => ({
  ...jest.requireActual('@/lib/auth'),
  useAuth: jest.fn(),
}))

// Mock user data for different roles
export const mockUsers = {
  superAdmin: {
    id: 1,
    email: 'admin@example.com',
    first_name: 'Super',
    last_name: 'Admin',
    username: 'superadmin',
    full_name: 'Super Admin',
    role: 'super_admin' as const,
    status: 'active',
    is_email_verified: true,
    is_active: true,
    is_approved: true,
    created_at: '2024-01-01T00:00:00Z',
  },
  organizationUser: {
    id: 2,
    email: 'org@example.com',
    first_name: 'Org',
    last_name: 'User',
    username: 'orguser',
    full_name: 'Org User',
    role: 'organization_user' as const,
    organization_id: 1,
    organization_name: 'Test Org',
    status: 'active',
    is_email_verified: true,
    is_active: true,
    is_approved: true,
    created_at: '2024-01-01T00:00:00Z',
  },
  generalUser: {
    id: 3,
    email: 'user@example.com',
    first_name: 'General',
    last_name: 'User',
    username: 'generaluser',
    full_name: 'General User',
    role: 'general_user' as const,
    status: 'active',
    is_email_verified: true,
    is_active: true,
    is_approved: true,
    created_at: '2024-01-01T00:00:00Z',
  },
  unauthenticated: null,
}

// Mock AuthProvider for testing
interface MockAuthProviderProps {
  children: ReactNode
  user?: User | null
  isAuthenticated?: boolean
  isLoading?: boolean
  error?: string | null
}

export function MockAuthProvider({ 
  children, 
  user = null, 
  isAuthenticated = false, 
  isLoading = false, 
  error = null 
}: MockAuthProviderProps) {
  const mockAuthContext = {
    user,
    isAuthenticated,
    isLoading,
    error,
    login: jest.fn().mockResolvedValue(undefined),
    register: jest.fn().mockResolvedValue({ message: 'Registration successful' }),
    logout: jest.fn().mockResolvedValue(undefined),
    updateProfile: jest.fn().mockResolvedValue(undefined),
    refreshUser: jest.fn().mockResolvedValue(undefined),
    clearError: jest.fn(),
    googleCallback: jest.fn().mockResolvedValue({ success: true }),
  }

  // Mock the useAuth hook to return our mock context
  const { useAuth } = require('@/lib/auth')
  useAuth.mockReturnValue(mockAuthContext)
  
  return <>{children}</>
}

// Custom render function that includes AuthProvider
interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  authProps?: Partial<MockAuthProviderProps>
}

export function renderWithAuth(
  ui: React.ReactElement,
  options: CustomRenderOptions = {}
) {
  const { authProps = {}, ...renderOptions } = options

  function Wrapper({ children }: { children: ReactNode }) {
    return <MockAuthProvider {...authProps}>{children}</MockAuthProvider>
  }

  return render(ui, { wrapper: Wrapper, ...renderOptions })
}

// Helper functions for common test scenarios
export function renderWithSuperAdmin(ui: React.ReactElement, options: CustomRenderOptions = {}) {
  return renderWithAuth(ui, {
    ...options,
    authProps: {
      user: mockUsers.superAdmin,
      isAuthenticated: true,
      isLoading: false,
      ...options.authProps,
    },
  })
}

export function renderWithOrganizationUser(ui: React.ReactElement, options: CustomRenderOptions = {}) {
  return renderWithAuth(ui, {
    ...options,
    authProps: {
      user: mockUsers.organizationUser,
      isAuthenticated: true,
      isLoading: false,
      ...options.authProps,
    },
  })
}

export function renderWithGeneralUser(ui: React.ReactElement, options: CustomRenderOptions = {}) {
  return renderWithAuth(ui, {
    ...options,
    authProps: {
      user: mockUsers.generalUser,
      isAuthenticated: true,
      isLoading: false,
      ...options.authProps,
    },
  })
}

export function renderWithUnauthenticated(ui: React.ReactElement, options: CustomRenderOptions = {}) {
  return renderWithAuth(ui, {
    ...options,
    authProps: {
      user: null,
      isAuthenticated: false,
      isLoading: false,
      ...options.authProps,
    },
  })
}

export function renderWithLoading(ui: React.ReactElement, options: CustomRenderOptions = {}) {
  return renderWithAuth(ui, {
    ...options,
    authProps: {
      user: null,
      isAuthenticated: false,
      isLoading: true,
      ...options.authProps,
    },
  })
}

// Re-export everything from testing-library
export * from '@testing-library/react'
export { render } from '@testing-library/react' 