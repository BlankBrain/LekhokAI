'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { cn } from '@/lib/utils';
import Image from 'next/image';
import { useState, useMemo, useCallback, memo } from 'react';
import {
  SignInButton,
  SignUpButton,
  SignedIn,
  SignedOut,
  UserButton,
  useUser,
} from '@clerk/nextjs';
import { User, Shield, Menu, X } from 'lucide-react';

function NavComponent() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, isLoaded } = useUser();
  const [showMobileMenu, setShowMobileMenu] = useState(false);

  // Memoize navigation links to prevent recreation on every render
  const publicLinks = useMemo(() => [
    { href: '/', label: 'Home' }
  ], []);

  const protectedLinks = useMemo(() => [
    { href: '/generate', label: 'Generate Story' },
    { href: '/generate-caption', label: 'Generate Caption' },
    { href: '/characters', label: 'Characters' },
    { href: '/history', label: 'History' },
    { href: '/analytics', label: 'Analytics' },
    { href: '/settings', label: 'Settings' },
  ], []);

  // Memoize user role computation
  const userRole = useMemo(() => 
    user?.publicMetadata?.role as string || 'general_user', 
    [user?.publicMetadata?.role]
  );
  
  const isAdmin = useMemo(() => 
    userRole === 'admin' || userRole === 'super_admin', 
    [userRole]
  );

  // Use useCallback for event handlers to prevent recreation
  const handleLogoClick = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    setShowMobileMenu(false);
    router.push('/');
  }, [router]);

  const handleLinkClick = useCallback(() => {
    setShowMobileMenu(false);
  }, []);

  return (
    <nav className="sticky top-0 z-50 w-full glass shadow-glass border-b border-white/30 backdrop-blur-glass">
      <div className="container mx-auto px-4 sm:px-6 py-3">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div 
            onClick={handleLogoClick}
            className="flex items-center space-x-2 sm:space-x-3 group cursor-pointer focus:outline-none"
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                handleLogoClick(e as any);
              }
            }}
          >
            <LogoWithFallback />
            <span 
              className="text-xl sm:text-2xl font-bold tracking-tight transition-colors duration-200 select-none"
              style={{ 
                color: '#22345C',
                '--hover-color': '#E6A426'
              } as React.CSSProperties & { '--hover-color': string }}
              onMouseEnter={(e) => {
                e.currentTarget.style.color = '#E6A426';
                const aiSpan = e.currentTarget.querySelector('span');
                if (aiSpan) aiSpan.style.color = '#22345C';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.color = '#22345C';
                const aiSpan = e.currentTarget.querySelector('span');
                if (aiSpan) aiSpan.style.color = '#E6A426';
              }}
            >
              Karigor<span 
                className="font-black transition-colors duration-200"
                style={{ color: '#E6A426' }}
              >AI</span>
            </span>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden lg:flex items-center space-x-6">
            {/* Public Navigation Links */}
            {publicLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                data-testid={`nav-link-${link.label.toLowerCase().replace(/\s+/g, '-')}`}
                className={cn(
                  'text-sm font-semibold transition-colors hover:text-gold',
                  pathname === link.href ? 'text-techno underline underline-offset-4' : 'text-techno/80'
                )}
              >
                {link.label}
              </Link>
            ))}

            {/* Protected Navigation Links - Only show if authenticated */}
            <SignedIn>
              {protectedLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  data-testid={`nav-link-${link.label.toLowerCase().replace(/\s+/g, '-')}`}
                  className={cn(
                    'text-sm font-semibold transition-colors hover:text-gold',
                    pathname === link.href ? 'text-techno underline underline-offset-4' : 'text-techno/80'
                  )}
                >
                  {link.label}
                </Link>
              ))}

              {/* Profile Link */}
              <Link
                href="/profile"
                data-testid="nav-link-profile"
                className={cn(
                  'text-sm font-semibold transition-colors hover:text-gold',
                  pathname === '/profile' ? 'text-techno underline underline-offset-4' : 'text-techno/80'
                )}
              >
                Profile
              </Link>

              {/* Admin Link - Only show for admin users */}
              {isAdmin && (
                <Link
                  href="/admin"
                  data-testid="nav-link-admin"
                  className={cn(
                    'text-sm font-semibold transition-colors hover:text-gold flex items-center gap-1',
                    pathname.startsWith('/admin') ? 'text-techno underline underline-offset-4' : 'text-techno/80'
                  )}
                >
                  <Shield className="w-3 h-3" />
                  Admin
                </Link>
              )}
            </SignedIn>

            {/* Authentication Section */}
            <SignedIn>
              {/* User Button with custom appearance */}
              <div className="flex items-center space-x-3">
                {user && (
                  <div className="text-right hidden xl:block">
                    <p className="text-sm font-medium text-techno">
                      {user.firstName} {user.lastName}
                    </p>
                    <p className="text-xs text-techno/60 capitalize">
                      {userRole.replace('_', ' ')}
                    </p>
                  </div>
                )}
                <UserButton 
                  afterSignOutUrl="/"
                  appearance={{
                    elements: {
                      avatarBox: "w-10 h-10",
                      userButtonPopoverCard: "shadow-xl",
                      userButtonPopoverActionButton: "hover:bg-gray-100",
                    }
                  }}
                />
              </div>
            </SignedIn>

            <SignedOut>
              {/* Login/Register Buttons */}
              <div className="flex items-center space-x-4">
                <SignInButton mode="redirect">
                  <button 
                    data-testid="nav-login-button"
                    className="text-sm font-semibold text-techno/80 hover:text-techno transition-colors"
                  >
                    Login
                  </button>
                </SignInButton>
                <SignUpButton mode="redirect">
                  <button 
                    data-testid="nav-signup-button"
                    className="bg-gradient-to-r from-techno to-techno/90 hover:from-techno/90 hover:to-techno text-white px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 shadow-md hover:shadow-lg"
                  >
                    Sign Up
                  </button>
                </SignUpButton>
              </div>
            </SignedOut>
          </div>

          {/* Mobile Menu Button */}
          <div className="lg:hidden flex items-center space-x-2">
            {/* Mobile User Avatar (if authenticated) */}
            <SignedIn>
              <UserButton 
                afterSignOutUrl="/"
                appearance={{
                  elements: {
                    avatarBox: "w-8 h-8",
                  }
                }}
              />
            </SignedIn>
            
            <button
              onClick={() => setShowMobileMenu(!showMobileMenu)}
              data-testid="mobile-menu-toggle"
              aria-label="Toggle mobile menu"
              className="p-2 rounded-lg bg-white/10 hover:bg-white/20 backdrop-blur-sm border border-white/20 transition-colors"
            >
              {showMobileMenu ? (
                <X className="w-5 h-5 text-techno" />
              ) : (
                <Menu className="w-5 h-5 text-techno" />
              )}
            </button>
          </div>
        </div>

        {/* Mobile Menu */}
        {showMobileMenu && (
          <div className="lg:hidden mt-4 pb-4 border-t border-white/20 pt-4">
            <div className="flex flex-col space-y-3">
              {/* Public Links */}
              {publicLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={handleLinkClick}
                  className={cn(
                    'text-sm font-semibold transition-colors hover:text-gold px-2 py-1 rounded',
                    pathname === link.href ? 'text-techno bg-gold/10' : 'text-techno/80'
                  )}
                >
                  {link.label}
                </Link>
              ))}

              {/* Protected Links */}
              <SignedIn>
                {protectedLinks.map((link) => (
                  <Link
                    key={link.href}
                    href={link.href}
                    onClick={handleLinkClick}
                    className={cn(
                      'text-sm font-semibold transition-colors hover:text-gold px-2 py-1 rounded',
                      pathname === link.href ? 'text-techno bg-gold/10' : 'text-techno/80'
                    )}
                  >
                    {link.label}
                  </Link>
                ))}

                <Link
                  href="/profile"
                  onClick={handleLinkClick}
                  className={cn(
                    'text-sm font-semibold transition-colors hover:text-gold px-2 py-1 rounded',
                    pathname === '/profile' ? 'text-techno bg-gold/10' : 'text-techno/80'
                  )}
                >
                  Profile
                </Link>

                {/* Admin Link for mobile */}
                {isAdmin && (
                  <Link
                    href="/admin"
                    onClick={handleLinkClick}
                    className={cn(
                      'text-sm font-semibold transition-colors hover:text-gold px-2 py-1 rounded flex items-center gap-1',
                      pathname.startsWith('/admin') ? 'text-techno bg-gold/10' : 'text-techno/80'
                    )}
                  >
                    <Shield className="w-3 h-3" />
                    Admin Panel
                  </Link>
                )}

                {/* User Info in Mobile */}
                {user && (
                  <div className="border-t border-white/20 pt-3 mt-3">
                    <div className="px-2 py-2 bg-white/5 rounded-lg">
                      <p className="text-sm font-medium text-techno">
                        {user.firstName} {user.lastName}
                      </p>
                      <p className="text-xs text-techno/60">{user.emailAddresses[0]?.emailAddress}</p>
                      <div className="flex items-center space-x-2 mt-2">
                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          Active
                        </span>
                        {isAdmin && (
                          <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                            <Shield className="w-3 h-3 mr-1" />
                            Admin
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                )}
              </SignedIn>

              {/* Login/Register for non-authenticated users */}
              <SignedOut>
                <div className="border-t border-white/20 pt-3 mt-3 flex flex-col space-y-2">
                  <SignInButton mode="redirect">
                    <button className="text-sm font-semibold text-techno/80 hover:text-techno transition-colors px-2 py-1 text-left">
                      Login
                    </button>
                  </SignInButton>
                  <SignUpButton mode="redirect">
                    <button className="bg-gradient-to-r from-techno to-techno/90 hover:from-techno/90 hover:to-techno text-white px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 shadow-md hover:shadow-lg text-center w-full">
                      Sign Up
                    </button>
                  </SignUpButton>
                </div>
              </SignedOut>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}

// Export memoized navigation component for better performance
export const Nav = memo(NavComponent);

function LogoWithFallback() {
  const [imgError, setImgError] = useState(false);
  
  if (imgError) {
    return (
      <div className="w-10 h-10 flex items-center justify-center bg-techno/10 rounded-md text-techno font-bold text-lg">
        KAI
      </div>
    );
  }
  
  return (
    <Image
      src="/logo.png"
      alt="KarigorAI Logo"
      width={40}
      height={40}
      className="rounded-md bg-white object-contain"
      onError={() => setImgError(true)}
      priority
    />
  );
}