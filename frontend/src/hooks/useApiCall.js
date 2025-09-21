/**
 * Custom React Hook for API calls with error handling and loading states
 */

import { useState, useEffect, useCallback } from 'react';
import errorService from '../services/errorService';
import dataConsolidationService from '../services/dataConsolidationService';

/**
 * Hook for single API calls with error handling
 */
export const useApiCall = (apiCall, options = {}) => {
  const {
    immediate = false,
    dependencies = [],
    context = 'API_CALL',
    fallbackData = null,
    onSuccess = null,
    onError = null,
    onRetry = null
  } = options;

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [retryCount, setRetryCount] = useState(0);
  const [isFallback, setIsFallback] = useState(false);
  const [warning, setWarning] = useState(null);

  const execute = useCallback(async (callOptions = {}) => {
    try {
      setLoading(true);
      setError(null);
      setWarning(null);
      setIsFallback(false);

      const result = await errorService.makeApiCall(apiCall, {
        context,
        fallbackData,
        onRetry: (retries, error) => {
          setRetryCount(this.retryConfig.maxRetries - retries);
          if (onRetry) onRetry(retries, error);
        }
      });

      setData(result.data);
      setIsFallback(result.isFallback || false);
      
      if (onSuccess) {
        onSuccess(result.data, result);
      }

      return result;
    } catch (err) {
      const enhancedError = errorService.enhanceError(err, context);
      setError(enhancedError);
      
      if (onError) {
        onError(enhancedError);
      }

      throw enhancedError;
    } finally {
      setLoading(false);
    }
  }, [apiCall, context, fallbackData, onSuccess, onError, onRetry]);

  // Execute immediately if requested
  useEffect(() => {
    if (immediate && apiCall) {
      execute();
    }
  }, [immediate, execute, ...dependencies]);

  const reset = useCallback(() => {
    setData(null);
    setError(null);
    setLoading(false);
    setRetryCount(0);
    setIsFallback(false);
    setWarning(null);
  }, []);

  return {
    data,
    loading,
    error,
    retryCount,
    isFallback,
    warning,
    execute,
    reset,
    isOnline: errorService.isOnline
  };
};

/**
 * Hook for API calls with data consolidation and fallback
 */
export const useApiWithFallback = (apiCall, key, options = {}) => {
  const {
    immediate = false,
    dependencies = [],
    context = `API_${key.toUpperCase()}`,
    fallbackData = null,
    useCache = true,
    onSuccess = null,
    onError = null
  } = options;

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [source, setSource] = useState(null);
  const [isFallback, setIsFallback] = useState(false);
  const [warning, setWarning] = useState(null);

  const execute = useCallback(async (callOptions = {}) => {
    try {
      setLoading(true);
      setError(null);
      setWarning(null);
      setIsFallback(false);
      setSource(null);

      const result = await dataConsolidationService.getDataWithFallback(key, apiCall, {
        context,
        fallbackData,
        useCache,
        ...callOptions
      });

      setData(result.data);
      setSource(result.source);
      setIsFallback(result.isFallback);
      setWarning(result.warning);

      if (onSuccess) {
        onSuccess(result.data, result);
      }

      return result;
    } catch (err) {
      const enhancedError = errorService.enhanceError(err, context);
      setError(enhancedError);
      
      if (onError) {
        onError(enhancedError);
      }

      throw enhancedError;
    } finally {
      setLoading(false);
    }
  }, [apiCall, key, context, fallbackData, useCache, onSuccess, onError]);

  // Execute immediately if requested
  useEffect(() => {
    if (immediate && apiCall) {
      execute();
    }
  }, [immediate, execute, ...dependencies]);

  const reset = useCallback(() => {
    setData(null);
    setError(null);
    setLoading(false);
    setSource(null);
    setIsFallback(false);
    setWarning(null);
  }, []);

  return {
    data,
    loading,
    error,
    source,
    isFallback,
    warning,
    execute,
    reset,
    isOnline: errorService.isOnline
  };
};

/**
 * Hook for multiple API calls with data consolidation
 */
export const useConsolidatedApiCalls = (apiCalls, options = {}) => {
  const {
    immediate = false,
    dependencies = [],
    context = 'CONSOLIDATED_API_CALLS',
    requiredData = [],
    optionalData = [],
    onPartialSuccess = null,
    onCompleteFailure = null,
    onSuccess = null
  } = options;

  const [data, setData] = useState({});
  const [errors, setErrors] = useState({});
  const [warnings, setWarnings] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isComplete, setIsComplete] = useState(true);
  const [isPartial, setIsPartial] = useState(false);
  const [isFailed, setIsFailed] = useState(false);

  const execute = useCallback(async (callOptions = {}) => {
    try {
      setLoading(true);
      setErrors({});
      setWarnings([]);
      setIsComplete(true);
      setIsPartial(false);
      setIsFailed(false);

      const result = await dataConsolidationService.consolidateApiCalls(apiCalls, {
        context,
        requiredData,
        optionalData,
        onPartialSuccess: (partialResult) => {
          setIsPartial(true);
          setIsComplete(false);
          if (onPartialSuccess) {
            onPartialSuccess(partialResult);
          }
        },
        onCompleteFailure: (failureResult) => {
          setIsFailed(true);
          setIsComplete(false);
          if (onCompleteFailure) {
            onCompleteFailure(failureResult);
          }
        },
        ...callOptions
      });

      setData(result.data);
      setErrors(result.errors);
      setWarnings(result.warnings);
      setIsComplete(result.isComplete);
      setIsPartial(result.isPartial);
      setIsFailed(result.isFailed);

      if (onSuccess) {
        onSuccess(result);
      }

      return result;
    } catch (err) {
      const enhancedError = errorService.enhanceError(err, context);
      setErrors({ general: enhancedError });
      setIsFailed(true);
      setIsComplete(false);
      throw enhancedError;
    } finally {
      setLoading(false);
    }
  }, [apiCalls, context, requiredData, optionalData, onPartialSuccess, onCompleteFailure, onSuccess]);

  // Execute immediately if requested
  useEffect(() => {
    if (immediate && apiCalls && Object.keys(apiCalls).length > 0) {
      execute();
    }
  }, [immediate, execute, ...dependencies]);

  const reset = useCallback(() => {
    setData({});
    setErrors({});
    setWarnings([]);
    setLoading(false);
    setIsComplete(true);
    setIsPartial(false);
    setIsFailed(false);
  }, []);

  return {
    data,
    errors,
    warnings,
    loading,
    isComplete,
    isPartial,
    isFailed,
    execute,
    reset,
    isOnline: errorService.isOnline
  };
};

/**
 * Hook for network status monitoring
 */
export const useNetworkStatus = () => {
  const [isOnline, setIsOnline] = useState(navigator.onLine);

  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  return isOnline;
};

/**
 * Hook for error statistics
 */
export const useErrorStats = () => {
  const [stats, setStats] = useState(errorService.getErrorStats());

  const updateStats = useCallback(() => {
    setStats(errorService.getErrorStats());
  }, []);

  useEffect(() => {
    const interval = setInterval(updateStats, 30000); // Update every 30 seconds
    return () => clearInterval(interval);
  }, [updateStats]);

  return {
    ...stats,
    updateStats
  };
};

/**
 * Hook for cache statistics
 */
export const useCacheStats = () => {
  const [stats, setStats] = useState(dataConsolidationService.getCacheStats());

  const updateStats = useCallback(() => {
    setStats(dataConsolidationService.getCacheStats());
  }, []);

  useEffect(() => {
    const interval = setInterval(updateStats, 60000); // Update every minute
    return () => clearInterval(interval);
  }, [updateStats]);

  return {
    ...stats,
    updateStats
  };
};
