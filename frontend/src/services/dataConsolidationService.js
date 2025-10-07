/**
 * Data Consolidation Service for Frontend
 * Handles partial failures and provides fallback data strategies
 */

class DataConsolidationService {
  constructor() {
    this.cache = new Map();
    this.cacheExpiry = 5 * 60 * 1000; // 5 minutes
    this.fallbackData = new Map();
    this.setupFallbackData();
  }

  /**
   * Setup fallback data for critical resources
   */
  setupFallbackData() {
    // Fallback data for when APIs fail
    this.fallbackData.set('patients', []);
    this.fallbackData.set('sessions', []);
    this.fallbackData.set('claims', []);
    this.fallbackData.set('users', []);
    this.fallbackData.set('claimStatuses', [
      { value: 'draft', label: 'Draft' },
      { value: 'submitted', label: 'Submitted' },
      { value: 'approved', label: 'Approved' },
      { value: 'denied', label: 'Denied' },
      { value: 'pending', label: 'Pending' }
    ]);
    this.fallbackData.set('serviceTypes', [
      { value: 'individual', label: 'Individual Therapy' },
      { value: 'group', label: 'Group Therapy' },
      { value: 'family', label: 'Family Therapy' },
      { value: 'assessment', label: 'Assessment' }
    ]);
    this.fallbackData.set('analytics', {
      total_claims: 0,
      approval_rate: 0,
      total_amount: 0,
      pending_claims: 0
    });
  }

  /**
   * Consolidate multiple API calls with graceful degradation
   */
  async consolidateApiCalls(apiCalls, options = {}) {
    const {
      context = 'CONSOLIDATED_API_CALL',
      requiredData = [], // Data that must be available for the page to function
      optionalData = [], // Data that can fail without breaking the page
      onPartialSuccess = null,
      onCompleteFailure = null
    } = options;

    const results = {
      data: {},
      errors: {},
      warnings: [],
      isComplete: true,
      isPartial: false,
      isFailed: false
    };

    // Execute all API calls in parallel
    const promises = Object.entries(apiCalls).map(async ([key, apiCall]) => {
      try {
        const response = await apiCall();

        // Handle both old APIResponse format and new direct array format
        let data;
        if (response.data?.data && typeof response.data === 'object' && !Array.isArray(response.data)) {
          // Old APIResponse format: { data: [...], metadata: {...}, success: true }
          data = response.data.data;
        } else if (Array.isArray(response.data)) {
          // New direct array format: [...]
          data = response.data;
        } else if (response.data && typeof response.data === 'object') {
          // Single object response (not array)
          data = response.data;
        } else {
          // Fallback to response itself
          data = response;
        }
        
        // Cache successful responses
        this.setCache(key, data);
        
        results.data[key] = data;
        return { key, success: true, data };
      } catch (error) {
        console.warn(`API call failed for ${key}:`, error);
        
        // Try to get cached data
        const cachedData = this.getCache(key);
        if (cachedData) {
          results.data[key] = cachedData;
          results.warnings.push(`${key} using cached data due to API failure`);
          return { key, success: true, data: cachedData, fromCache: true };
        }
        
        // Use fallback data if available
        const fallbackData = this.fallbackData.get(key);
        if (fallbackData) {
          results.data[key] = fallbackData;
          results.warnings.push(`${key} using fallback data due to API failure`);
          return { key, success: true, data: fallbackData, fromFallback: true };
        }
        
        results.errors[key] = error;
        return { key, success: false, error };
      }
    });

    const responses = await Promise.allSettled(promises);
    
    // Process results
    responses.forEach((response) => {
      if (response.status === 'fulfilled') {
        const { key, success, data, fromCache, fromFallback } = response.value;
        if (success) {
          results.data[key] = data;
          if (fromCache) {
            results.warnings.push(`${key} loaded from cache`);
          }
          if (fromFallback) {
            results.warnings.push(`${key} loaded from fallback data`);
          }
        } else {
          results.errors[key] = response.value.error;
        }
      } else {
        const key = Object.keys(apiCalls)[responses.indexOf(response)];
        results.errors[key] = response.reason;
      }
    });

    // Determine overall status
    const requiredDataAvailable = requiredData.every(key => results.data[key] !== undefined);
    const hasErrors = Object.keys(results.errors).length > 0;
    const hasData = Object.keys(results.data).length > 0;

    if (!requiredDataAvailable) {
      results.isComplete = false;
      results.isFailed = true;
      if (onCompleteFailure) {
        onCompleteFailure(results);
      }
    } else if (hasErrors && hasData) {
      results.isComplete = false;
      results.isPartial = true;
      if (onPartialSuccess) {
        onPartialSuccess(results);
      }
    }

    return results;
  }

  /**
   * Get data with fallback strategy
   */
  async getDataWithFallback(key, apiCall, options = {}) {
    const {
      context = 'DATA_WITH_FALLBACK',
      fallbackData = null,
      useCache = true,
      cacheKey = key
    } = options;

    try {
      // Try API call first
      const response = await apiCall();
      const data = response.data?.data || response.data || response;
      
      // Cache successful response
      if (useCache) {
        this.setCache(cacheKey, data);
      }
      
      return {
        data,
        source: 'api',
        isFallback: false,
        error: null
      };
    } catch (error) {
      console.warn(`API call failed for ${key}, trying fallback strategies`);
      
      // Try cached data
      if (useCache) {
        const cachedData = this.getCache(cacheKey);
        if (cachedData) {
          return {
            data: cachedData,
            source: 'cache',
            isFallback: false,
            error: null,
            warning: 'Using cached data due to API failure'
          };
        }
      }
      
      // Try fallback data
      const fallback = fallbackData || this.fallbackData.get(key);
      if (fallback) {
        return {
          data: fallback,
          source: 'fallback',
          isFallback: true,
          error: null,
          warning: 'Using fallback data due to API failure'
        };
      }
      
      // Complete failure
      return {
        data: null,
        source: 'none',
        isFallback: false,
        error: error,
        warning: 'No data available'
      };
    }
  }

  /**
   * Cache management
   */
  setCache(key, data) {
    this.cache.set(key, {
      data,
      timestamp: Date.now()
    });
  }

  getCache(key) {
    const cached = this.cache.get(key);
    if (!cached) return null;
    
    // Check if cache is expired
    if (Date.now() - cached.timestamp > this.cacheExpiry) {
      this.cache.delete(key);
      return null;
    }
    
    return cached.data;
  }

  clearCache(key = null) {
    if (key) {
      this.cache.delete(key);
    } else {
      this.cache.clear();
    }
  }

  /**
   * Get cache statistics
   */
  getCacheStats() {
    const now = Date.now();
    const entries = Array.from(this.cache.entries());
    
    return {
      totalEntries: entries.length,
      expiredEntries: entries.filter(([_, value]) => 
        now - value.timestamp > this.cacheExpiry
      ).length,
      validEntries: entries.filter(([_, value]) => 
        now - value.timestamp <= this.cacheExpiry
      ).length
    };
  }

  /**
   * Set custom fallback data
   */
  setFallbackData(key, data) {
    this.fallbackData.set(key, data);
  }

  /**
   * Get fallback data
   */
  getFallbackData(key) {
    return this.fallbackData.get(key);
  }

  /**
   * Validate data structure
   */
  validateDataStructure(data, expectedStructure) {
    if (!data || typeof data !== 'object') {
      return { isValid: false, errors: ['Data is not an object'] };
    }

    const errors = [];
    
    for (const [key, type] of Object.entries(expectedStructure)) {
      if (!(key in data)) {
        errors.push(`Missing required field: ${key}`);
        continue;
      }
      
      const actualType = Array.isArray(data[key]) ? 'array' : typeof data[key];
      if (actualType !== type) {
        errors.push(`Field ${key} expected ${type}, got ${actualType}`);
      }
    }
    
    return {
      isValid: errors.length === 0,
      errors
    };
  }

  /**
   * Merge partial data results
   */
  mergePartialData(partialResults) {
    const merged = {
      data: {},
      errors: {},
      warnings: [],
      isComplete: true,
      isPartial: false
    };

    partialResults.forEach(result => {
      Object.assign(merged.data, result.data);
      Object.assign(merged.errors, result.errors);
      merged.warnings.push(...result.warnings);
      
      if (!result.isComplete) {
        merged.isComplete = false;
        merged.isPartial = true;
      }
    });

    return merged;
  }
}

// Create singleton instance
const dataConsolidationService = new DataConsolidationService();

export default dataConsolidationService;
