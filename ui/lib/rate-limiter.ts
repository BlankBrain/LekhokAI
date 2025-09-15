/**
 * Simple client-side rate limiter to prevent excessive API calls
 */

import React from 'react';

interface RateLimitConfig {
  maxRequests: number;
  windowMs: number;
  retryAfterMs?: number;
}

interface RequestRecord {
  timestamp: number;
  endpoint: string;
}

class RateLimiter {
  private requests: RequestRecord[] = [];
  private configs: Map<string, RateLimitConfig> = new Map();
  private blockedUntil: Map<string, number> = new Map();

  constructor() {
    // Configure rate limits for different endpoints
    this.configs.set('caption', {
      maxRequests: 5,
      windowMs: 60 * 1000, // 1 minute
      retryAfterMs: 60 * 1000 // 1 minute retry delay
    });
    
    this.configs.set('story', {
      maxRequests: 10,
      windowMs: 60 * 1000, // 1 minute
      retryAfterMs: 30 * 1000 // 30 seconds retry delay
    });
    
    this.configs.set('default', {
      maxRequests: 20,
      windowMs: 60 * 1000, // 1 minute
      retryAfterMs: 10 * 1000 // 10 seconds retry delay
    });
  }

  private cleanOldRequests(windowMs: number): void {
    const now = Date.now();
    this.requests = this.requests.filter(req => now - req.timestamp < windowMs);
  }

  private getConfig(endpoint: string): RateLimitConfig {
    return this.configs.get(endpoint) || this.configs.get('default')!;
  }

  canMakeRequest(endpoint: string): boolean {
    const now = Date.now();
    const config = this.getConfig(endpoint);
    
    // Check if we're currently blocked
    const blockedUntil = this.blockedUntil.get(endpoint);
    if (blockedUntil && now < blockedUntil) {
      return false;
    }
    
    // Clean old requests
    this.cleanOldRequests(config.windowMs);
    
    // Count requests for this endpoint in the current window
    const recentRequests = this.requests.filter(
      req => req.endpoint === endpoint && now - req.timestamp < config.windowMs
    );
    
    return recentRequests.length < config.maxRequests;
  }

  recordRequest(endpoint: string): void {
    const now = Date.now();
    this.requests.push({
      timestamp: now,
      endpoint
    });
  }

  blockEndpoint(endpoint: string, retryAfterMs?: number): void {
    const config = this.getConfig(endpoint);
    const delay = retryAfterMs || config.retryAfterMs || 60000;
    this.blockedUntil.set(endpoint, Date.now() + delay);
  }

  getTimeUntilNextRequest(endpoint: string): number {
    const now = Date.now();
    const config = this.getConfig(endpoint);
    
    // Check if we're currently blocked
    const blockedUntil = this.blockedUntil.get(endpoint);
    if (blockedUntil && now < blockedUntil) {
      return blockedUntil - now;
    }
    
    // Clean old requests
    this.cleanOldRequests(config.windowMs);
    
    // Count requests for this endpoint in the current window
    const recentRequests = this.requests.filter(
      req => req.endpoint === endpoint && now - req.timestamp < config.windowMs
    );
    
    if (recentRequests.length < config.maxRequests) {
      return 0; // Can make request now
    }
    
    // Find the oldest request in the current window
    const oldestRequest = recentRequests.reduce((oldest, req) => 
      req.timestamp < oldest.timestamp ? req : oldest
    );
    
    // Time until the oldest request falls out of the window
    return (oldestRequest.timestamp + config.windowMs) - now;
  }

  getRemainingRequests(endpoint: string): number {
    const config = this.getConfig(endpoint);
    this.cleanOldRequests(config.windowMs);
    
    const recentRequests = this.requests.filter(
      req => req.endpoint === endpoint && Date.now() - req.timestamp < config.windowMs
    );
    
    return Math.max(0, config.maxRequests - recentRequests.length);
  }

  getStatus(endpoint: string): {
    canMakeRequest: boolean;
    remainingRequests: number;
    timeUntilNextRequest: number;
    isBlocked: boolean;
  } {
    const now = Date.now();
    const blockedUntil = this.blockedUntil.get(endpoint);
    const isBlocked = blockedUntil ? now < blockedUntil : false;
    
    return {
      canMakeRequest: this.canMakeRequest(endpoint),
      remainingRequests: this.getRemainingRequests(endpoint),
      timeUntilNextRequest: this.getTimeUntilNextRequest(endpoint),
      isBlocked
    };
  }
}

// Global rate limiter instance
export const rateLimiter = new RateLimiter();

// React hook for rate limiting
export function useRateLimit(endpoint: string) {
  const [status, setStatus] = React.useState(() => rateLimiter.getStatus(endpoint));
  
  React.useEffect(() => {
    const updateStatus = () => {
      setStatus(rateLimiter.getStatus(endpoint));
    };
    
    // Update status every second
    const interval = setInterval(updateStatus, 1000);
    
    return () => clearInterval(interval);
  }, [endpoint]);
  
  const makeRequest = React.useCallback(async (requestFn: () => Promise<any>) => {
    if (!rateLimiter.canMakeRequest(endpoint)) {
      throw new Error(`Rate limit exceeded for ${endpoint}. Please wait ${Math.ceil(rateLimiter.getTimeUntilNextRequest(endpoint) / 1000)} seconds.`);
    }
    
    rateLimiter.recordRequest(endpoint);
    setStatus(rateLimiter.getStatus(endpoint));
    
    try {
      const result = await requestFn();
      return result;
    } catch (error: any) {
      // Check if it's a rate limit error from the server
      if (error.message && (
        error.message.includes('429') || 
        error.message.includes('quota') || 
        error.message.includes('rate limit')
      )) {
        // Block this endpoint for a longer period
        rateLimiter.blockEndpoint(endpoint, 120000); // 2 minutes
        setStatus(rateLimiter.getStatus(endpoint));
      }
      throw error;
    }
  }, [endpoint]);
  
  return {
    ...status,
    makeRequest
  };
}

// Utility function to format time remaining
export function formatTimeRemaining(ms: number): string {
  if (ms <= 0) return '0s';
  
  const seconds = Math.ceil(ms / 1000);
  if (seconds < 60) return `${seconds}s`;
  
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  
  if (remainingSeconds === 0) return `${minutes}m`;
  return `${minutes}m ${remainingSeconds}s`;
}

export default rateLimiter; 