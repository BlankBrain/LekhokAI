"use client";

import React, { Component, ReactNode } from 'react';
import { AlertTriangle, RefreshCw, Home, WifiOff } from 'lucide-react';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  showReload?: boolean;
  showHome?: boolean;
}

interface State {
  hasError: boolean;
  error: Error | null;
  errorInfo: any;
  isChunkError: boolean;
  retryCount: number;
}

class ErrorBoundary extends Component<Props, State> {
  private retryTimeouts: NodeJS.Timeout[] = [];

  constructor(props: Props) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
      isChunkError: false,
      retryCount: 0
    };

    // Listen for chunk loading errors globally
    if (typeof window !== 'undefined') {
      window.addEventListener('error', this.handleGlobalError);
      window.addEventListener('unhandledrejection', this.handleUnhandledRejection);
    }
  }

  componentWillUnmount() {
    if (typeof window !== 'undefined') {
      window.removeEventListener('error', this.handleGlobalError);
      window.removeEventListener('unhandledrejection', this.handleUnhandledRejection);
    }
    this.retryTimeouts.forEach(clearTimeout);
  }

  handleGlobalError = (event: ErrorEvent) => {
    // Detect chunk loading errors
    if (this.isChunkLoadingError(event.error || event.message)) {
      this.handleChunkError(new Error('Chunk loading failed'));
    }
  };

  handleUnhandledRejection = (event: PromiseRejectionEvent) => {
    // Detect chunk loading promise rejections
    if (this.isChunkLoadingError(event.reason)) {
      event.preventDefault(); // Prevent unhandled rejection error
      this.handleChunkError(new Error('Chunk loading failed'));
    }
  };

  isChunkLoadingError(error: any): boolean {
    const errorMessage = error?.message || error?.toString() || '';
    const chunkErrorPatterns = [
      'ChunkLoadError',
      'Loading chunk',
      'chunk load failed',
      'Failed to import',
      'Network Error',
      'Loading CSS chunk'
    ];

    return chunkErrorPatterns.some(pattern => 
      errorMessage.toLowerCase().includes(pattern.toLowerCase())
    );
  }

  handleChunkError(error: Error) {
    if (this.state.retryCount < 3) {
      // Auto-retry chunk loading errors up to 3 times
      const timeout = setTimeout(() => {
        window.location.reload();
      }, 1000 * (this.state.retryCount + 1)); // Exponential backoff
      
      this.retryTimeouts.push(timeout);
      
      this.setState(prevState => ({
        retryCount: prevState.retryCount + 1
      }));
    } else {
      // After 3 failed attempts, show error boundary
      this.setState({
        hasError: true,
        error,
        isChunkError: true
      });
    }
  }

  static getDerivedStateFromError(error: Error): Partial<State> {
    const isChunkError = error?.message?.includes('ChunkLoadError') || 
                        error?.message?.includes('Loading chunk') ||
                        error?.message?.includes('chunk load failed');

    return {
      hasError: true,
      error,
      errorInfo: null,
      isChunkError
    };
  }

  componentDidCatch(error: Error, errorInfo: any) {
    console.error('Error caught by boundary:', error, errorInfo);
    
    // Check if it's a chunk loading error
    const isChunkError = this.isChunkLoadingError(error);
    
    this.setState({
      error,
      errorInfo,
      isChunkError
    });

    // If it's a chunk error and retry count is low, attempt auto-recovery
    if (isChunkError && this.state.retryCount < 2) {
      this.handleChunkError(error);
    }
  }

  handleReload = () => {
    window.location.reload();
  };

  handleHome = () => {
    window.location.href = '/';
  };

  handleRetry = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null
    });
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      const { isChunkError, retryCount } = this.state;

      return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
          <div className="max-w-md w-full bg-white/10 backdrop-blur-xl rounded-xl border border-white/20 p-8 text-center">
            <div className={`w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 ${
              isChunkError ? 'bg-orange-500/20' : 'bg-red-500/20'
            }`}>
              {isChunkError ? (
                <WifiOff className="w-8 h-8 text-orange-400" />
              ) : (
                <AlertTriangle className="w-8 h-8 text-red-400" />
              )}
            </div>
            
            <h2 className="text-2xl font-bold text-white mb-2">
              {isChunkError ? 'Connection Issue' : 'Something went wrong'}
            </h2>
            
            <p className="text-gray-300 mb-6">
              {isChunkError 
                ? `Unable to load application resources. ${retryCount > 0 ? `Retried ${retryCount} time${retryCount > 1 ? 's' : ''}.` : ''} Please check your connection and try again.`
                : 'An unexpected error occurred. Please try again or refresh the page.'
              }
            </p>

            {isChunkError && (
              <div className="mb-6 p-4 bg-orange-500/10 rounded-lg border border-orange-500/20">
                <h3 className="text-orange-400 font-semibold mb-2">Troubleshooting Tips:</h3>
                <ul className="text-sm text-orange-300 text-left space-y-1">
                  <li>• Check your internet connection</li>
                  <li>• Clear your browser cache</li>
                  <li>• Try refreshing the page</li>
                  <li>• If the problem persists, try again in a few minutes</li>
                </ul>
              </div>
            )}
            
            {process.env.NODE_ENV === 'development' && this.state.error && !isChunkError && (
              <div className="mb-6 p-4 bg-red-500/10 rounded-lg border border-red-500/20 text-left">
                <h3 className="text-red-400 font-semibold mb-2">Error Details:</h3>
                <p className="text-sm text-red-300 font-mono break-all">
                  {this.state.error.message}
                </p>
                {this.state.errorInfo && (
                  <details className="mt-2">
                    <summary className="text-red-400 cursor-pointer">Stack Trace</summary>
                    <pre className="text-xs text-red-300 mt-2 overflow-x-auto">
                      {this.state.errorInfo.componentStack}
                    </pre>
                  </details>
                )}
              </div>
            )}
            
            <div className="flex gap-3 justify-center flex-wrap">
              {isChunkError && (
                <button
                  onClick={() => window.location.reload()}
                  className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-orange-600 to-orange-700 text-white rounded-lg hover:from-orange-700 hover:to-orange-800 transition-all duration-200 shadow-lg hover:shadow-xl"
                >
                  <RefreshCw className="w-4 h-4" />
                  Refresh Now
                </button>
              )}

              <button
                onClick={this.handleRetry}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all duration-200 shadow-lg hover:shadow-xl"
              >
                <RefreshCw className="w-4 h-4" />
                Try Again
              </button>
              
              {this.props.showReload !== false && !isChunkError && (
                <button
                  onClick={this.handleReload}
                  className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-gray-600 to-gray-700 text-white rounded-lg hover:from-gray-700 hover:to-gray-800 transition-all duration-200 shadow-lg hover:shadow-xl"
                >
                  <RefreshCw className="w-4 h-4" />
                  Reload Page
                </button>
              )}
              
              {this.props.showHome !== false && (
                <button
                  onClick={this.handleHome}
                  className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-lg hover:from-purple-700 hover:to-purple-800 transition-all duration-200 shadow-lg hover:shadow-xl"
                >
                  <Home className="w-4 h-4" />
                  Home
                </button>
              )}
            </div>

            {isChunkError && (
              <p className="text-xs text-gray-400 mt-4">
                If this issue continues, please contact support with error code: CHUNK_LOAD_FAILED
              </p>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary; 