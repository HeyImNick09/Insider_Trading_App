/**
 * Performance Analyzer Utility
 * 
 * This utility helps identify performance bottlenecks in the application
 * by measuring render times, component re-renders, and API call performance.
 */

// Performance measurement for components
export const measureRenderTime = (componentName, callback) => {
  if (process.env.NODE_ENV !== 'development') return callback();
  
  console.time(`[PERF] ${componentName} render`);
  const result = callback();
  console.timeEnd(`[PERF] ${componentName} render`);
  
  return result;
};

// Track component re-renders
export class RenderCounter {
  constructor(componentName) {
    this.componentName = componentName;
    this.renderCount = 0;
    this.lastRenderTime = Date.now();
  }
  
  count() {
    if (process.env.NODE_ENV !== 'development') return;
    
    this.renderCount++;
    const now = Date.now();
    const timeSinceLastRender = now - this.lastRenderTime;
    this.lastRenderTime = now;
    
    console.log(`[PERF] ${this.componentName} rendered ${this.renderCount} times (${timeSinceLastRender}ms since last render)`);
  }
  
  reset() {
    this.renderCount = 0;
    this.lastRenderTime = Date.now();
  }
}

// API call performance tracking
export const measureApiCall = async (apiName, apiCall) => {
  if (process.env.NODE_ENV !== 'development') return apiCall();
  
  const startTime = performance.now();
  try {
    const result = await apiCall();
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    console.log(`[PERF] API call to ${apiName} took ${duration.toFixed(2)}ms`);
    
    // Log slow API calls
    if (duration > 1000) {
      console.warn(`[PERF WARNING] Slow API call detected: ${apiName} (${duration.toFixed(2)}ms)`);
    }
    
    return result;
  } catch (error) {
    const endTime = performance.now();
    console.error(`[PERF] API call to ${apiName} failed after ${(endTime - startTime).toFixed(2)}ms`, error);
    throw error;
  }
};

// Memory usage tracking
export const trackMemoryUsage = (componentName) => {
  if (process.env.NODE_ENV !== 'development' || !window.performance || !window.performance.memory) return;
  
  const { usedJSHeapSize, totalJSHeapSize } = window.performance.memory;
  const usedMB = (usedJSHeapSize / 1048576).toFixed(2);
  const totalMB = (totalJSHeapSize / 1048576).toFixed(2);
  const percentUsed = ((usedJSHeapSize / totalJSHeapSize) * 100).toFixed(2);
  
  console.log(`[PERF] Memory usage in ${componentName}: ${usedMB}MB / ${totalMB}MB (${percentUsed}%)`);
};

// Performance report generator
export const generatePerformanceReport = (measurements) => {
  if (process.env.NODE_ENV !== 'development') return;
  
  console.group('Performance Report');
  console.log('Timestamp:', new Date().toISOString());
  
  // Component render times
  if (measurements.renderTimes && measurements.renderTimes.length > 0) {
    console.group('Component Render Times');
    measurements.renderTimes.forEach(item => {
      console.log(`${item.component}: ${item.time}ms`);
    });
    console.groupEnd();
  }
  
  // API call performance
  if (measurements.apiCalls && measurements.apiCalls.length > 0) {
    console.group('API Call Performance');
    measurements.apiCalls.forEach(item => {
      console.log(`${item.endpoint}: ${item.time}ms`);
    });
    console.groupEnd();
  }
  
  // Re-render counts
  if (measurements.reRenders && measurements.reRenders.length > 0) {
    console.group('Component Re-renders');
    measurements.reRenders.forEach(item => {
      console.log(`${item.component}: ${item.count} renders`);
    });
    console.groupEnd();
  }
  
  console.groupEnd();
};

// Performance HOC for React components
export const withPerformanceTracking = (WrappedComponent, options = {}) => {
  const { 
    trackRenders = true, 
    trackRenderTime = true,
    trackMemory = false,
    componentName = WrappedComponent.displayName || WrappedComponent.name || 'Component'
  } = options;
  
  return function PerformanceTrackedComponent(props) {
    // Only track in development
    if (process.env.NODE_ENV !== 'development') {
      return <WrappedComponent {...props} />;
    }
    
    // Track render count
    React.useEffect(() => {
      if (trackRenders) {
        console.log(`[PERF] ${componentName} mounted`);
        return () => {
          console.log(`[PERF] ${componentName} unmounted`);
        };
      }
    }, []);
    
    // Track memory usage
    React.useEffect(() => {
      if (trackMemory) {
        trackMemoryUsage(componentName);
      }
    });
    
    // Render with timing
    if (trackRenderTime) {
      console.time(`[PERF] ${componentName} render`);
      const result = <WrappedComponent {...props} />;
      console.timeEnd(`[PERF] ${componentName} render`);
      return result;
    }
    
    return <WrappedComponent {...props} />;
  };
};

// Bundle size analyzer helper
export const analyzeBundleSize = () => {
  if (process.env.NODE_ENV !== 'development') return;
  
  console.log('[PERF] To analyze bundle size, run: npm run build -- --stats');
  console.log('[PERF] Then use the generated stats.json with tools like webpack-bundle-analyzer');
};

export default {
  measureRenderTime,
  RenderCounter,
  measureApiCall,
  trackMemoryUsage,
  generatePerformanceReport,
  withPerformanceTracking,
  analyzeBundleSize
};
