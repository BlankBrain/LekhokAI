/**
 * Component Barrel Export
 * 
 * This file provides optimized imports for commonly used components
 * to reduce bundle size and improve chunk loading performance.
 */

// UI Components (lazy loaded for better code splitting)
export { default as ErrorBoundary } from './ErrorBoundary';
export { Nav } from './nav';

// Auth Components
export { ClerkProtectedRoute } from './ClerkProtectedRoute';
export { default as RoleBasedAccess } from './RoleBasedAccess';

// Admin Components
export { AdminNotificationBadge } from './AdminNotificationBadge';

// Utility Components  
export { CharacterLimits } from './CharacterLimits';

// Re-export commonly used UI components for better tree shaking
export * from './ui/button';
export * from './ui/card';
export * from './ui/input';
export * from './ui/label';
export * from './ui/textarea';
export * from './ui/alert';
export * from './ui/badge';
export * from './ui/dialog';