import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Improve hydration handling
  reactStrictMode: true,
  
  // Fix workspace root warning
  outputFileTracingRoot: process.cwd(),
  
  // Custom webpack configuration for development
  webpack: (config, { dev, isServer }) => {
    if (dev && !isServer) {
      // Add hydration filter for client-side development builds
      const originalEntry = config.entry;
      config.entry = async () => {
        const entries = await originalEntry();
        
        // Prepend hydration filter to main app entry
        if (entries['main-app'] && Array.isArray(entries['main-app'])) {
          entries['main-app'].unshift('./lib/hydration-filter.ts');
        }
        
        return entries;
      };
    }
    
    return config;
  },
};

export default nextConfig;
