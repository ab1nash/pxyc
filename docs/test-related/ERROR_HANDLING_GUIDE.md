# Frontend Error Handling and Data Consolidation Guide

This guide explains the comprehensive error handling and data consolidation system implemented for the frontend application.

## Overview

The frontend error handling system provides:
- **Automatic retry mechanisms** for failed API calls
- **Offline detection** and graceful degradation
- **Data consolidation** for handling partial failures
- **Fallback data strategies** when APIs are unavailable
- **User-friendly error messages** with context
- **Caching** for improved performance and offline support

## Architecture

### Core Services

1. **ErrorService** (`src/services/errorService.js`)
   - Centralized error handling and retry logic
   - Network status monitoring
   - Error enhancement with user-friendly messages
   - Error logging and statistics

2. **DataConsolidationService** (`src/services/dataConsolidationService.js`)
   - Handles partial API failures
   - Provides fallback data strategies
   - Manages caching with expiration
   - Data validation and merging

3. **Enhanced API** (`src/services/enhancedApi.js`)
   - Wraps all API calls with error handling
   - Integrates retry mechanisms and fallback data
   - Provides data consolidation utilities

### React Hooks

4. **useApiCall** (`src/hooks/useApiCall.js`)
   - `useApiCall` - Single API calls with error handling
   - `useApiWithFallback` - API calls with fallback data
   - `useConsolidatedApiCalls` - Multiple API calls with consolidation
   - `useNetworkStatus` - Network connectivity monitoring
   - `useErrorStats` - Error statistics
   - `useCacheStats` - Cache statistics

### UI Components

5. **ErrorBoundary** (`src/components/ErrorBoundary.jsx`)
   - `ErrorDisplay` - Displays errors with retry options
   - `LoadingState` - Loading indicators with retry
   - `EmptyState` - Empty state displays
   - `NetworkStatusIndicator` - Offline status indicator
   - `ErrorBoundary` - React error boundary for catching render errors

## Usage Examples

### Basic API Call with Error Handling

```javascript
import { useApiCall } from '../hooks/useApiCall';
import { patientApi } from '../services/enhancedApi';

const MyComponent = () => {
  const { data, loading, error, execute, retryCount } = useApiCall(
    () => patientApi.getPatients('clinic_id'),
    {
      immediate: true,
      context: 'GET_PATIENTS',
      onSuccess: (data) => console.log('Patients loaded:', data),
      onError: (error) => console.error('Failed to load patients:', error)
    }
  );

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.userMessage}</div>;
  
  return <div>{data?.length} patients loaded</div>;
};
```

### API Call with Fallback Data

```javascript
import { useApiWithFallback } from '../hooks/useApiCall';
import { claimApi } from '../services/enhancedApi';

const ClaimsComponent = () => {
  const { data, loading, error, source, isFallback, warning } = useApiWithFallback(
    () => claimApi.getClaims('clinic_id'),
    'claims',
    {
      immediate: true,
      fallbackData: [], // Empty array if API fails
      onSuccess: (data) => console.log('Claims loaded from:', source)
    }
  );

  return (
    <div>
      {warning && <div>Warning: {warning}</div>}
      {isFallback && <div>Using fallback data</div>}
      <div>{data?.length} claims loaded</div>
    </div>
  );
};
```

### Multiple API Calls with Consolidation

```javascript
import { useConsolidatedApiCalls } from '../hooks/useApiCall';
import { claimApi, enumsApi } from '../services/enhancedApi';

const ClaimsPage = () => {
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
    {
      claims: () => claimApi.getClaims('clinic_id'),
      analytics: () => claimApi.getClaimsAnalytics('clinic_id'),
      claimStatuses: () => enumsApi.getClaimStatuses()
    },
    {
      immediate: true,
      context: 'CLAIMS_PAGE',
      requiredData: ['claims'], // Must have claims data
      optionalData: ['analytics', 'claimStatuses'], // Can fail without breaking page
      onPartialSuccess: (result) => console.warn('Some data failed:', result.errors),
      onCompleteFailure: (result) => console.error('Critical data failed:', result.errors)
    }
  );

  const claims = data.claims || [];
  const analytics = data.analytics || { total_claims: 0 };
  const claimStatuses = data.claimStatuses || [];

  if (loading) return <LoadingState message="Loading claims..." />;
  if (isFailed) return <ErrorDisplay error={errors.general} onRetry={reloadData} />;

  return (
    <div>
      {warnings.map((warning, i) => (
        <ErrorDisplay key={i} warning={warning} />
      ))}
      <div>{claims.length} claims loaded</div>
    </div>
  );
};
```

### Using Error Display Components

```javascript
import { ErrorDisplay, LoadingState, EmptyState, NetworkStatusIndicator } from '../components/ErrorBoundary';

const MyComponent = () => {
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const isOnline = useNetworkStatus();

  return (
    <div>
      <NetworkStatusIndicator isOnline={isOnline} onRetry={handleRetry} />
      
      {loading && <LoadingState message="Loading data..." showRetry onRetry={handleRetry} />}
      
      {error && (
        <ErrorDisplay
          error={error}
          onRetry={handleRetry}
          onDismiss={() => setError(null)}
          context="Data Loading"
          showDetails={true}
        />
      )}
      
      {!loading && !error && data.length === 0 && (
        <EmptyState
          message="No data available"
          action={<Button onClick={handleRetry}>Retry</Button>}
        />
      )}
    </div>
  );
};
```

## Configuration

### Error Service Configuration

```javascript
// In errorService.js
const retryConfig = {
  maxRetries: 3,           // Maximum number of retries
  baseDelay: 1000,         // Initial delay in milliseconds
  maxDelay: 10000,         // Maximum delay in milliseconds
  retryCondition: (error) => {
    // Custom retry logic
    return !error.response || error.response.status >= 500;
  }
};
```

### Data Consolidation Configuration

```javascript
// In dataConsolidationService.js
const cacheExpiry = 5 * 60 * 1000; // 5 minutes

// Set custom fallback data
dataConsolidationService.setFallbackData('customData', {
  items: [],
  metadata: { source: 'fallback' }
});
```

## Error Types and Handling

### Network Errors
- **NETWORK_OFFLINE**: User is offline
- **NETWORK_ERROR**: Connection failed
- **SERVER_ERROR**: 5xx HTTP errors
- **UNAUTHORIZED**: 401 authentication errors
- **FORBIDDEN**: 403 permission errors
- **NOT_FOUND**: 404 resource not found
- **RATE_LIMITED**: 429 too many requests

### Error Enhancement
All errors are enhanced with:
- User-friendly messages
- Context information
- Timestamp
- Error type classification
- Retry recommendations

## Caching Strategy

### Cache Management
- Automatic caching of successful API responses
- Configurable cache expiration (default: 5 minutes)
- Cache statistics and monitoring
- Manual cache clearing

### Fallback Data
- Predefined fallback data for critical resources
- Custom fallback data per API call
- Graceful degradation when APIs fail

## Best Practices

### 1. Use Appropriate Hooks
- `useApiCall` for single API calls
- `useApiWithFallback` for calls that need fallback data
- `useConsolidatedApiCalls` for multiple related API calls

### 2. Handle Loading States
- Always show loading indicators
- Provide retry options for failed calls
- Use skeleton screens for better UX

### 3. Error Display
- Show user-friendly error messages
- Provide retry mechanisms
- Log detailed errors for debugging
- Handle different error types appropriately

### 4. Data Consolidation
- Identify required vs optional data
- Use fallback data when possible
- Handle partial failures gracefully
- Cache data for offline support

### 5. Network Awareness
- Monitor network status
- Show offline indicators
- Disable features when offline
- Queue actions for when online

## Migration Guide

### From Basic API Calls

**Before:**
```javascript
const [data, setData] = useState([]);
const [loading, setLoading] = useState(false);
const [error, setError] = useState(null);

const loadData = async () => {
  try {
    setLoading(true);
    const response = await api.getData();
    setData(response.data);
  } catch (err) {
    setError(err.message);
  } finally {
    setLoading(false);
  }
};
```

**After:**
```javascript
const { data, loading, error, execute } = useApiCall(
  () => api.getData(),
  { immediate: true, context: 'GET_DATA' }
);
```

### From Multiple API Calls

**Before:**
```javascript
const [data1, setData1] = useState([]);
const [data2, setData2] = useState([]);
const [loading, setLoading] = useState(false);
const [error, setError] = useState(null);

const loadAllData = async () => {
  try {
    setLoading(true);
    const [res1, res2] = await Promise.all([
      api.getData1(),
      api.getData2()
    ]);
    setData1(res1.data);
    setData2(res2.data);
  } catch (err) {
    setError(err.message);
  } finally {
    setLoading(false);
  }
};
```

**After:**
```javascript
const { data, loading, errors, execute } = useConsolidatedApiCalls(
  {
    data1: () => api.getData1(),
    data2: () => api.getData2()
  },
  { immediate: true, context: 'LOAD_ALL_DATA' }
);

const data1 = data.data1 || [];
const data2 = data.data2 || [];
```

## Monitoring and Debugging

### Error Statistics
```javascript
import { useErrorStats } from '../hooks/useApiCall';

const { total, errors, success, errorRate, updateStats } = useErrorStats();
```

### Cache Statistics
```javascript
import { useCacheStats } from '../hooks/useApiCall';

const { totalEntries, validEntries, expiredEntries, updateStats } = useCacheStats();
```

### Debug Mode
Set `NODE_ENV=development` to enable detailed error logging and debugging information.

## Testing

### Unit Tests
Test error handling scenarios:
- Network failures
- Server errors
- Retry mechanisms
- Fallback data usage
- Cache behavior

### Integration Tests
Test complete user flows:
- Page loading with API failures
- Retry functionality
- Offline/online transitions
- Data consolidation

## Performance Considerations

- Cache frequently accessed data
- Use appropriate retry delays
- Implement request deduplication
- Monitor error rates and adjust retry strategies
- Use fallback data to prevent complete page failures

This error handling system ensures a robust, user-friendly experience even when backend services are unreliable or unavailable.
