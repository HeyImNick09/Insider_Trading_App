import React, { lazy, Suspense } from 'react';
import { Box, CircularProgress } from '@mui/material';

/**
 * Creates a dynamically imported component with a loading fallback
 * @param {Function} importFunc - Dynamic import function (e.g., () => import('./Component'))
 * @param {Object} options - Configuration options
 * @param {React.Component} options.fallback - Custom fallback component (optional)
 * @param {boolean} options.preload - Whether to preload the component (optional)
 * @returns {React.Component} - Lazy-loaded component with Suspense
 */
export const createDynamicComponent = (importFunc, options = {}) => {
  const LazyComponent = lazy(importFunc);
  
  // Preload the component if specified
  if (options.preload) {
    importFunc();
  }
  
  // Default loading fallback
  const DefaultFallback = () => (
    <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', p: 2 }}>
      <CircularProgress size={40} />
    </Box>
  );
  
  const FallbackComponent = options.fallback || DefaultFallback;
  
  return (props) => (
    <Suspense fallback={<FallbackComponent />}>
      <LazyComponent {...props} />
    </Suspense>
  );
};

/**
 * Preloads a component without rendering it
 * Useful for preloading components that will likely be needed soon
 * @param {Function} importFunc - Dynamic import function
 */
export const preloadComponent = (importFunc) => {
  importFunc();
};
