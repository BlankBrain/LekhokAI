import { clerkMiddleware, createRouteMatcher } from '@clerk/nextjs/server'

// Define public routes more comprehensively
const isPublicRoute = createRouteMatcher([
  '/',
  '/auth(.*)',
  '/api/webhooks/clerk',
  '/clerk-test',
  '/sign-in(.*)',
  '/sign-up(.*)',
])

// Define protected routes explicitly for better performance
const isProtectedRoute = createRouteMatcher([
  '/generate(.*)',
  '/characters(.*)',
  '/history(.*)',
  '/profile(.*)',
  '/admin(.*)',
  '/analytics(.*)',
  '/settings(.*)',
  '/generate-caption(.*)',
])

export default clerkMiddleware((auth, request) => {
  // Only protect routes that need protection
  if (isProtectedRoute(request) && !isPublicRoute(request)) {
    auth().protect()
  }
})

export const config = {
  matcher: [
    // More specific matcher to reduce middleware overhead
    '/((?!_next/static|_next/image|favicon.ico|logo.png|.*\\.(?:svg|png|jpg|jpeg|gif|webp|ico|css|js|woff|woff2|ttf|eot)).*)',
    // Include API routes
    '/(api|trpc)(.*)',
  ],
}