import { useState, useEffect, useCallback } from 'react';
import { debounce } from '../utils/debounce';
import useApiCache from './useApiCache';

/**
 * Custom hook for debounced search with API caching
 * @param {string} url - The API endpoint URL
 * @param {Object} options - Configuration options
 * @param {Object} options.initialParams - Initial URL parameters
 * @param {number} options.debounceTime - Debounce time in milliseconds (default: 300ms)
 * @param {number} options.cacheDuration - Duration in milliseconds to cache the response
 * @param {Function} options.transformResponse - Function to transform the response data
 * @returns {Object} - { data, loading, error, setSearchQuery, setParams, refetch }
 */
const useDebounceSearch = (url, options = {}) => {
  const {
    initialParams = {},
    debounceTime = 300,
    cacheDuration,
    transformResponse,
  } = options;

  const [searchQuery, setSearchQuery] = useState('');
  const [params, setParams] = useState({ ...initialParams });

  // Update params with debounced search query
  useEffect(() => {
    const handler = debounce(() => {
      setParams(prevParams => ({
        ...prevParams,
        search: searchQuery
      }));
    }, debounceTime);

    handler();

    return () => {
      // This is a cleanup function that will run when the component unmounts
      // or when searchQuery changes
    };
  }, [searchQuery, debounceTime]);

  // Use API cache hook with the current params
  const {
    data,
    loading,
    error,
    refetch,
    clearCache
  } = useApiCache(url, {
    params,
    cacheDuration,
    transformResponse
  });

  // Function to update search query with debouncing
  const handleSearchChange = useCallback((value) => {
    setSearchQuery(value);
  }, []);

  // Function to update multiple params at once
  const updateParams = useCallback((newParams) => {
    setParams(prevParams => ({
      ...prevParams,
      ...newParams
    }));
  }, []);

  // Function to clear all params except those specified
  const clearParams = useCallback((keepParams = []) => {
    const paramsToKeep = keepParams.reduce((acc, param) => {
      if (params[param] !== undefined) {
        acc[param] = params[param];
      }
      return acc;
    }, {});
    
    setParams(paramsToKeep);
    setSearchQuery('');
  }, [params]);

  return {
    data,
    loading,
    error,
    searchQuery,
    params,
    setSearchQuery: handleSearchChange,
    updateParams,
    clearParams,
    refetch,
    clearCache
  };
};

export default useDebounceSearch;
