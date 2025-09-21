/**
 * Universal Error Wrapper Component
 * Wraps any component with comprehensive error handling, loading states, and data consolidation
 * No need to modify existing components - just wrap them!
 */

import React, { useState, useCallback } from 'react';
import { ErrorDisplay, LoadingState, NetworkStatusIndicator } from './ErrorBoundary';
import { useConsolidatedApiCalls, useNetworkStatus } from '../hooks/useApiCall';

/**
 * Higher-Order Component for wrapping components with error handling
 */
export const withErrorHandling = (WrappedComponent, options = {}) => {
  const {
    apiCalls = {},
    requiredData = [],
    optionalData = [],
    context = 'WRAPPED_COMPONENT',
    fallbackData = {},
    enableCaching = true,
    showNetworkStatus = true,
    showLoadingState = true,
    onPartialSuccess = null,
    onCompleteFailure = null,
    onSuccess = null
  } = options;

  return function ErrorWrappedComponent(props) {
    const isOnline = useNetworkStatus();
    const [isInitialized, setIsInitialized] = useState(false);

    // Consolidated API calls
    const {
      data,
      errors,
      warnings,
      loading,
      isComplete,
      isPartial,
      isFailed,
      execute: reloadData
    } = useConsolidatedApiCalls(
      apiCalls,
      {
        immediate: true,
        context,
        requiredData,
        optionalData,
        onPartialSuccess: (result) => {
          if (onPartialSuccess) onPartialSuccess(result);
        },
        onCompleteFailure: (result) => {
          if (onCompleteFailure) onCompleteFailure(result);
        },
        onSuccess: (result) => {
          if (onSuccess) onSuccess(result);
          setIsInitialized(true);
        }
      }
    );

    // Merge API data with fallback data
    const mergedData = { ...fallbackData, ...data };

    // Show loading state
    if (loading && showLoadingState) {
      return (
        <LoadingState 
          message="Loading data..."
          showRetry={isFailed}
          onRetry={reloadData}
        />
      );
    }

    // Show error state if critical data failed
    if (isFailed && requiredData.length > 0) {
      return (
        <div>
          {showNetworkStatus && <NetworkStatusIndicator isOnline={isOnline} onRetry={reloadData} />}
          <ErrorDisplay
            error={errors.general || errors[requiredData[0]]}
            onRetry={reloadData}
            context={context}
            showDetails={true}
          />
        </div>
      );
    }

    // Render the wrapped component with enhanced props
    return (
      <div>
        {showNetworkStatus && <NetworkStatusIndicator isOnline={isOnline} onRetry={reloadData} />}
        
        {/* Show warnings for partial failures */}
        {warnings.map((warning, index) => (
          <ErrorDisplay
            key={index}
            warning={warning}
            onDismiss={() => {}}
          />
        ))}

        {/* Show errors for individual API failures */}
        {Object.entries(errors).map(([key, error]) => (
          <ErrorDisplay
            key={key}
            error={error}
            context={`${key} API`}
            onRetry={() => reloadData()}
          />
        ))}

        <WrappedComponent
          {...props}
          // Enhanced props
          data={mergedData}
          loading={loading}
          errors={errors}
          warnings={warnings}
          isComplete={isComplete}
          isPartial={isPartial}
          isFailed={isFailed}
          isOnline={isOnline}
          reloadData={reloadData}
          isInitialized={isInitialized}
        />
      </div>
    );
  };
};

/**
 * Hook-based Error Wrapper for functional components
 */
export const useErrorWrapper = (apiCalls, options = {}) => {
  const {
    requiredData = [],
    optionalData = [],
    context = 'ERROR_WRAPPER',
    fallbackData = {},
    onPartialSuccess = null,
    onCompleteFailure = null,
    onSuccess = null
  } = options;

  const isOnline = useNetworkStatus();
  const [isInitialized, setIsInitialized] = useState(false);

  const {
    data,
    errors,
    warnings,
    loading,
    isComplete,
    isPartial,
    isFailed,
    execute: reloadData
  } = useConsolidatedApiCalls(
    apiCalls,
    {
      immediate: true,
      context,
      requiredData,
      optionalData,
      onPartialSuccess: (result) => {
        if (onPartialSuccess) onPartialSuccess(result);
      },
      onCompleteFailure: (result) => {
        if (onCompleteFailure) onCompleteFailure(result);
      },
      onSuccess: (result) => {
        if (onSuccess) onSuccess(result);
        setIsInitialized(true);
      }
    }
  );

  // Merge API data with fallback data
  const mergedData = { ...fallbackData, ...data };

  return {
    data: mergedData,
    loading,
    errors,
    warnings,
    isComplete,
    isPartial,
    isFailed,
    isOnline,
    isInitialized,
    reloadData
  };
};

/**
 * Simple Error Boundary Wrapper
 */
export const ErrorBoundaryWrapper = ({ children, fallback = null }) => {
  const [hasError, setHasError] = useState(false);
  const [error, setError] = useState(null);

  // Error handling function (currently unused but kept for future use)
  // const handleError = useCallback((error) => {
  //   setHasError(true);
  //   setError(error);
  // }, []);

  const handleRetry = useCallback(() => {
    setHasError(false);
    setError(null);
  }, []);

  if (hasError) {
    return fallback || (
      <ErrorDisplay
        error={error}
        onRetry={handleRetry}
        context="Error Boundary"
        showDetails={true}
      />
    );
  }

  return children;
};

/**
 * Page-level Error Wrapper with common patterns
 */
export const PageErrorWrapper = ({ 
  children, 
  apiCalls = {},
  requiredData = [],
  optionalData = [],
  context = 'PAGE',
  fallbackData = {},
  showNetworkStatus = true,
  showLoadingState = true,
  onPartialSuccess = null,
  onCompleteFailure = null
}) => {
  const isOnline = useNetworkStatus();
  const [isInitialized, setIsInitialized] = useState(false);

  const {
    data,
    errors,
    warnings,
    loading,
    isComplete,
    isPartial,
    isFailed,
    execute: reloadData
  } = useConsolidatedApiCalls(
    apiCalls,
    {
      immediate: true,
      context,
      requiredData,
      optionalData,
      onPartialSuccess: (result) => {
        if (onPartialSuccess) onPartialSuccess(result);
      },
      onCompleteFailure: (result) => {
        if (onCompleteFailure) onCompleteFailure(result);
      },
      onSuccess: () => setIsInitialized(true)
    }
  );

  const mergedData = { ...fallbackData, ...data };

  // Show loading state
  if (loading && showLoadingState) {
    return (
      <LoadingState 
        message="Loading page data..."
        showRetry={isFailed}
        onRetry={reloadData}
      />
    );
  }

  // Show error state if critical data failed
  if (isFailed && requiredData.length > 0) {
    return (
      <div>
        {showNetworkStatus && <NetworkStatusIndicator isOnline={isOnline} onRetry={reloadData} />}
        <ErrorDisplay
          error={errors.general || errors[requiredData[0]]}
          onRetry={reloadData}
          context={context}
          showDetails={true}
        />
      </div>
    );
  }

  return (
    <div>
      {showNetworkStatus && <NetworkStatusIndicator isOnline={isOnline} onRetry={reloadData} />}
      
      {/* Show warnings for partial failures */}
      {warnings.map((warning, index) => (
        <ErrorDisplay
          key={index}
          warning={warning}
          onDismiss={() => {}}
        />
      ))}

      {/* Show errors for individual API failures */}
      {Object.entries(errors).map(([key, error]) => (
        <ErrorDisplay
          key={key}
          error={error}
          context={`${key} API`}
          onRetry={() => reloadData()}
        />
      ))}

      {typeof children === 'function' 
        ? children({
            data: mergedData,
            loading,
            errors,
            warnings,
            isComplete,
            isPartial,
            isFailed,
            isOnline,
            reloadData,
            isInitialized
          })
        : React.createElement(children, {
            data: mergedData,
            loading,
            errors,
            warnings,
            isComplete,
            isPartial,
            isFailed,
            isOnline,
            reloadData,
            isInitialized
          })
      }
    </div>
  );
};

const ErrorWrapper = {
  withErrorHandling,
  useErrorWrapper,
  ErrorBoundaryWrapper,
  PageErrorWrapper
};

export default ErrorWrapper;
