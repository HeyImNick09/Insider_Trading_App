import { useState, useEffect, useCallback, useRef } from 'react';
import axios from 'axios';

// Cache storage for API responses
const apiCache = new Map();

/**
 * Custom hook for making API requests with caching
 * @param {string} url - The API endpoint URL
 * @param {Object} options - Configuration options
 * @param {Object} options.params - URL parameters to include in the request
 * @param {number} options.cacheDuration - Duration in milliseconds to cache the response (default: 5 minutes)
 * @param {boolean} options.skipCache - Whether to skip the cache and force a fresh request
 * @param {Function} options.transformResponse - Function to transform the response data
 * @returns {Object} - { data, loading, error, refetch }
 */
const useApiCache = (url, options = {}) => {
  const {
    params = {},
    cacheDuration = 5 * 60 * 1000, // 5 minutes default
    skipCache = false,
    transformResponse = data => data,
  } = options;

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Use a ref to store the abort controller
  const abortControllerRef = useRef(null);
  
  // Generate a cache key based on the URL and params
  const getCacheKey = useCallback(() => {
    const sortedParams = Object.entries(params)
      .sort(([keyA], [keyB]) => keyA.localeCompare(keyB))
      .map(([key, value]) => `${key}=${value}`)
      .join('&');
      
    return `${url}?${sortedParams}`;
  }, [url, params]);

  // Check if the cached data is still valid
  const isCacheValid = useCallback((cachedData) => {
    if (!cachedData) return false;
    const now = Date.now();
    return now - cachedData.timestamp < cacheDuration;
  }, [cacheDuration]);

  // Fetch data function
  const fetchData = useCallback(async (forceRefresh = false) => {
    const cacheKey = getCacheKey();
    
    // Check cache first if not skipping
    if (!skipCache && !forceRefresh) {
      const cachedData = apiCache.get(cacheKey);
      if (isCacheValid(cachedData)) {
        setData(cachedData.data);
        setLoading(false);
        setError(null);
        return;
      }
    }
    
    // Cancel any in-flight requests
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    
    // Create a new abort controller
    abortControllerRef.current = new AbortController();
    
    try {
      setLoading(true);
      
      const response = await axios.get(url, {
        params,
        signal: abortControllerRef.current.signal
      });
      
      const transformedData = transformResponse(response.data);
      
      // Cache the response
      apiCache.set(cacheKey, {
        data: transformedData,
        timestamp: Date.now()
      });
      
      setData(transformedData);
      setError(null);
    } catch (err) {
      // Ignore aborted requests
      if (err.name === 'AbortError' || axios.isCancel(err)) {
        return;
      }
      
      setError(err.message || 'An error occurred while fetching data');
      console.error('API request error:', err);
    } finally {
      setLoading(false);
    }
  }, [url, params, skipCache, getCacheKey, isCacheValid, transformResponse]);

  // Initial fetch
  useEffect(() => {
    fetchData();
    
    // Cleanup function to abort any pending requests when unmounting
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, [fetchData]);

  // Function to manually refetch data
  const refetch = useCallback(() => fetchData(true), [fetchData]);

  // Clear cache for this URL
  const clearCache = useCallback(() => {
    const cacheKey = getCacheKey();
    apiCache.delete(cacheKey);
  }, [getCacheKey]);

  return { data, loading, error, refetch, clearCache };
};

// Utility function to clear the entire cache
useApiCache.clearAllCache = () => {
  apiCache.clear();
};

export default useApiCache;
