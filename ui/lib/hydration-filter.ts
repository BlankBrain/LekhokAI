// Hydration warning filter for browser extensions
// This file helps suppress known hydration warnings from browser extensions

if (typeof window !== 'undefined' && process.env.NODE_ENV === 'development') {
  // Store original console.error
  const originalConsoleError = console.error;
  
  // List of known browser extension attributes that cause hydration warnings
  const extensionAttributes = [
    'data-new-gr-c-s-check-loaded',
    'data-gr-ext-installed',
    'data-gramm_loaded',
    'data-gramm',
    'data-new-gr-c-s-loaded',
    'spellcheck'
  ];
  
  // Override console.error to filter hydration warnings
  console.error = (...args: any[]) => {
    const message = args[0];
    
    if (typeof message === 'string' && message.includes('hydration')) {
      // Check if the error is related to known browser extension attributes
      const isExtensionRelated = extensionAttributes.some(attr => 
        message.includes(attr) || args.some(arg => 
          typeof arg === 'string' && arg.includes(attr)
        )
      );
      
      if (isExtensionRelated) {
        // Log a more friendly message instead
        console.log('[Hydration Filter] Suppressed browser extension hydration warning:', {
          extensions: ['Grammarly or similar browser extension'],
          impact: 'No functional impact - UI works correctly',
          attributes: extensionAttributes.filter(attr => message.includes(attr))
        });
        return;
      }
    }
    
    // Call original console.error for all other messages
    originalConsoleError.apply(console, args);
  };
}