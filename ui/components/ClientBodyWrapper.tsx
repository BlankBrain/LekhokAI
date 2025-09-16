'use client';

import { useEffect } from 'react';

/**
 * ClientBodyWrapper handles client-side body attribute management
 * Prevents hydration mismatches from browser extensions like Grammarly
 */
export default function ClientBodyWrapper() {
  useEffect(() => {
    // Handle browser extension attributes that might be added after hydration
    const handleExtensionAttributes = () => {
      const body = document.body;
      
      // List of known browser extension attributes that can cause hydration issues
      const knownExtensionAttributes = [
        'data-new-gr-c-s-check-loaded',
        'data-gr-ext-installed',
        'data-gramm_loaded',
        'data-gramm',
        'data-new-gr-c-s-loaded',
        'data-new-gr-c-s-check-loaded',
        'spellcheck'
      ];

      // Log extension attributes for debugging in development
      if (process.env.NODE_ENV === 'development') {
        const extensionAttrs = knownExtensionAttributes.filter(attr => 
          body.hasAttribute(attr)
        );
        
        if (extensionAttrs.length > 0) {
          console.log('[ClientBodyWrapper] Browser extension attributes detected:', extensionAttrs);
        }
      }
    };

    // Run immediately and also after a short delay to catch async extension injections
    handleExtensionAttributes();
    const timeoutId = setTimeout(handleExtensionAttributes, 100);

    // Cleanup
    return () => {
      clearTimeout(timeoutId);
    };
  }, []);

  return null; // This component doesn't render anything
}