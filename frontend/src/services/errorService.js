/**
 * Centralized Error Handling Service for Frontend
 * Provides retry mechanisms, offline detection, and graceful degradation
 */

class ErrorService {
  constructor() {
    this.retryConfig = {
      maxRetries: 3,
      baseDelay: 1000, // 1 second
      maxDelay: 10000, // 10 seconds
      retryCondition: (error) => {
        // Retry on network errors, 5xx errors, or specific 4xx errors
        return (
          !error.response || // Network error
          error.response.status >= 500 || // Server error
          error.response.status === 408 || // Request timeout
          error.response.status === 429 // Too many requests
        );
      }
    };
    
    this.isOnline = navigator.onLine;
    this.setupOfflineDetection();
    this.errorLog = [];
    this.maxErrorLogSize = 100;
  }

  setupOfflineDetection() {
    window.addEventListener('online', () => {
      this.isOnline = true;
      this.notifyOnlineStatusChange(true);
    });

    window.addEventListener('offline', () => {
      this.isOnline = false;
      this.notifyOnlineStatusChange(false);
    });
  }

  notifyOnlineStatusChange(isOnline) {
    // Dispatch custom event for components to listen to
    window.dispatchEvent(new CustomEvent('networkStatusChange', { 
      detail: { isOnline } 
    }));
  }

  /**
   * Enhanced API call with retry mechanism and error handling
   */
  async makeApiCall(apiCall, options = {}) {
    const {
      retries = this.retryConfig.maxRetries,
      retryDelay = this.retryConfig.baseDelay,
      context = 'API_CALL',
      fallbackData = null,
      onRetry = null
    } = options;

    // Check if offline
    if (!this.isOnline) {
      throw new Error('Network is offline. Please check your connection.');
    }

    try {
      const response = await apiCall();
      
      // Log successful call
      this.logApiCall(context, 'SUCCESS', null);
      
      return response;
    } catch (error) {
      this.logApiCall(context, 'ERROR', error);
      
      // Check if we should retry
      if (retries > 0 && this.retryConfig.retryCondition(error)) {
        const delay = Math.min(
          retryDelay * Math.pow(2, this.retryConfig.maxRetries - retries),
          this.retryConfig.maxDelay
        );
        
        console.warn(`API call failed, retrying in ${delay}ms... (${retries} retries left)`);
        
        if (onRetry) {
          onRetry(retries, error);
        }
        
        await this.delay(delay);
        return this.makeApiCall(apiCall, {
          ...options,
          retries: retries - 1,
          retryDelay: delay * 2
        });
      }
      
      // All retries exhausted or non-retryable error
      const enhancedError = this.enhanceError(error, context);
      
      // Return fallback data if available
      if (fallbackData !== null) {
        console.warn(`API call failed, using fallback data for ${context}`);
        return { data: fallbackData, isFallback: true };
      }
      
      throw enhancedError;
    }
  }

  /**
   * Enhanced error with context and user-friendly messages
   */
  enhanceError(error, context) {
    const enhancedError = new Error();
    
    // Determine error type and message
    if (!this.isOnline) {
      enhancedError.type = 'NETWORK_OFFLINE';
      enhancedError.message = 'You are currently offline. Please check your internet connection.';
      enhancedError.userMessage = 'No internet connection available.';
    } else if (!error.response) {
      enhancedError.type = 'NETWORK_ERROR';
      enhancedError.message = 'Unable to connect to the server. Please try again later.';
      enhancedError.userMessage = 'Server connection failed.';
    } else if (error.response.status >= 500) {
      enhancedError.type = 'SERVER_ERROR';
      enhancedError.message = 'Server error occurred. Please try again later.';
      enhancedError.userMessage = 'Server is temporarily unavailable.';
    } else if (error.response.status === 401) {
      enhancedError.type = 'UNAUTHORIZED';
      enhancedError.message = 'Your session has expired. Please log in again.';
      enhancedError.userMessage = 'Please log in again.';
    } else if (error.response.status === 403) {
      enhancedError.type = 'FORBIDDEN';
      enhancedError.message = 'You do not have permission to perform this action.';
      enhancedError.userMessage = 'Access denied.';
    } else if (error.response.status === 404) {
      enhancedError.type = 'NOT_FOUND';
      enhancedError.message = 'The requested resource was not found.';
      enhancedError.userMessage = 'Resource not found.';
    } else if (error.response.status === 429) {
      enhancedError.type = 'RATE_LIMITED';
      enhancedError.message = 'Too many requests. Please wait before trying again.';
      enhancedError.userMessage = 'Please wait before trying again.';
    } else {
      enhancedError.type = 'UNKNOWN_ERROR';
      enhancedError.message = error.message || 'An unexpected error occurred.';
      enhancedError.userMessage = 'Something went wrong.';
    }
    
    enhancedError.context = context;
    enhancedError.originalError = error;
    enhancedError.timestamp = new Date().toISOString();
    enhancedError.statusCode = error.response?.status;
    
    return enhancedError;
  }

  /**
   * Log API calls for debugging and monitoring
   */
  logApiCall(context, status, error) {
    const logEntry = {
      context,
      status,
      timestamp: new Date().toISOString(),
      error: error ? {
        message: error.message,
        status: error.response?.status,
        type: error.type
      } : null
    };
    
    this.errorLog.push(logEntry);
    
    // Keep only recent logs
    if (this.errorLog.length > this.maxErrorLogSize) {
      this.errorLog = this.errorLog.slice(-this.maxErrorLogSize);
    }
    
    // Log to console in development
    if (process.env.NODE_ENV === 'development') {
      console.log(`[ErrorService] ${context}: ${status}`, logEntry);
    }
  }

  /**
   * Get error statistics
   */
  getErrorStats() {
    const total = this.errorLog.length;
    const errors = this.errorLog.filter(entry => entry.status === 'ERROR').length;
    const success = this.errorLog.filter(entry => entry.status === 'SUCCESS').length;
    
    return {
      total,
      errors,
      success,
      errorRate: total > 0 ? (errors / total) * 100 : 0
    };
  }

  /**
   * Utility function to delay execution
   */
  delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Check if error is retryable
   */
  isRetryableError(error) {
    return this.retryConfig.retryCondition(error);
  }

  /**
   * Get user-friendly error message
   */
  getUserFriendlyMessage(error) {
    if (error.userMessage) {
      return error.userMessage;
    }
    
    if (error.type === 'NETWORK_OFFLINE') {
      return 'You are currently offline. Please check your internet connection.';
    }
    
    if (error.type === 'NETWORK_ERROR') {
      return 'Unable to connect to the server. Please try again later.';
    }
    
    if (error.type === 'SERVER_ERROR') {
      return 'Server is temporarily unavailable. Please try again later.';
    }
    
    return 'Something went wrong. Please try again.';
  }

  /**
   * Clear error log
   */
  clearErrorLog() {
    this.errorLog = [];
  }
}

// Create singleton instance
const errorService = new ErrorService();

export default errorService;
