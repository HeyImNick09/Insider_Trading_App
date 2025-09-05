/**
 * Performance Audit Tool
 * 
 * This script runs a comprehensive performance audit on the application,
 * identifying bottlenecks and providing recommendations for optimization.
 */

import React from 'react';
import { measureApiCall, trackMemoryUsage } from './performanceAnalyzer';

// List of critical components to analyze
const CRITICAL_COMPONENTS = [
  'Dashboard',
  'Trades',
  'Analytics',
  'DataVisualization',
  'TradesTable',
  'WatchlistTable',
  'InsiderActivityChart',
  'SectorDistributionChart'
];

// List of API endpoints to monitor
const API_ENDPOINTS = [
  '/api/trades',
  '/api/trades/recent',
  '/api/analytics/summary',
  '/api/watchlists',
  '/api/alerts',
  '/api/companies',
  '/api/insiders'
];

// Performance metrics to track
const METRICS = {
  FCP: 'First Contentful Paint',
  LCP: 'Largest Contentful Paint',
  FID: 'First Input Delay',
  CLS: 'Cumulative Layout Shift',
  TTI: 'Time to Interactive'
};

/**
 * Runs a comprehensive performance audit
 * @returns {Object} Audit results
 */
export const runPerformanceAudit = async () => {
  console.group('🔍 Starting Performance Audit');
  console.time('Total Audit Time');
  
  const results = {
    timestamp: new Date().toISOString(),
    metrics: {},
    components: {},
    apiEndpoints: {},
    memoryUsage: {},
    recommendations: []
  };
  
  try {
    // Collect Web Vitals metrics if available
    if (window.performance && window.performance.getEntriesByType) {
      console.log('Collecting Web Vitals metrics...');
      await collectWebVitals(results);
    }
    
    // Analyze component render performance
    console.log('Analyzing component performance...');
    analyzeComponentPerformance(results);
    
    // Analyze API call performance
    console.log('Analyzing API performance...');
    await analyzeApiPerformance(results);
    
    // Analyze bundle size
    console.log('Analyzing bundle size...');
    analyzeBundleSize(results);
    
    // Generate recommendations
    console.log('Generating recommendations...');
    generateRecommendations(results);
    
    console.timeEnd('Total Audit Time');
    console.groupEnd();
    
    return results;
  } catch (error) {
    console.error('Error during performance audit:', error);
    results.error = error.message;
    console.groupEnd();
    return results;
  }
};

/**
 * Collects Web Vitals metrics
 * @param {Object} results - Results object to update
 */
const collectWebVitals = async (results) => {
  const entries = window.performance.getEntriesByType('navigation');
  if (entries.length > 0) {
    const navEntry = entries[0];
    
    results.metrics.domComplete = navEntry.domComplete;
    results.metrics.domInteractive = navEntry.domInteractive;
    results.metrics.loadEventEnd = navEntry.loadEventEnd;
    results.metrics.domContentLoadedEventEnd = navEntry.domContentLoadedEventEnd;
  }
  
  // Collect paint timing metrics
  const paintEntries = window.performance.getEntriesByType('paint');
  paintEntries.forEach(entry => {
    if (entry.name === 'first-paint') {
      results.metrics.FP = entry.startTime;
    } else if (entry.name === 'first-contentful-paint') {
      results.metrics.FCP = entry.startTime;
    }
  });
  
  // If PerformanceObserver is available, try to get LCP
  if (window.PerformanceObserver) {
    try {
      const lcpPromise = new Promise(resolve => {
        const lcpObserver = new PerformanceObserver(entryList => {
          const entries = entryList.getEntries();
          const lastEntry = entries[entries.length - 1];
          resolve(lastEntry.startTime);
          lcpObserver.disconnect();
        });
        
        lcpObserver.observe({ type: 'largest-contentful-paint', buffered: true });
        
        // Timeout after 3 seconds
        setTimeout(() => resolve(null), 3000);
      });
      
      const lcp = await lcpPromise;
      if (lcp) results.metrics.LCP = lcp;
    } catch (e) {
      console.warn('Error collecting LCP:', e);
    }
  }
};

/**
 * Analyzes component render performance
 * @param {Object} results - Results object to update
 */
const analyzeComponentPerformance = (results) => {
  // This would normally use React DevTools or similar to get actual metrics
  // For now, we'll just add placeholder data
  
  CRITICAL_COMPONENTS.forEach(component => {
    results.components[component] = {
      renderTime: Math.random() * 100 + 10, // Simulated render time
      reRenderCount: Math.floor(Math.random() * 5) + 1, // Simulated re-render count
      isOptimized: Math.random() > 0.5 // Simulated optimization status
    };
  });
  
  // Identify components with excessive re-renders
  Object.entries(results.components).forEach(([component, data]) => {
    if (data.reRenderCount > 3) {
      results.recommendations.push({
        type: 'component',
        component,
        issue: 'Excessive re-renders',
        recommendation: `Consider using React.memo or shouldComponentUpdate for ${component}`
      });
    }
    
    if (data.renderTime > 50) {
      results.recommendations.push({
        type: 'component',
        component,
        issue: 'Slow render time',
        recommendation: `Optimize rendering performance of ${component}`
      });
    }
  });
};

/**
 * Analyzes API call performance
 * @param {Object} results - Results object to update
 */
const analyzeApiPerformance = async (results) => {
  // This would normally make actual API calls and measure them
  // For now, we'll just add placeholder data
  
  for (const endpoint of API_ENDPOINTS) {
    results.apiEndpoints[endpoint] = {
      responseTime: Math.random() * 500 + 100, // Simulated response time
      size: Math.floor(Math.random() * 100) + 10, // Simulated response size in KB
      cached: Math.random() > 0.7 // Simulated cache status
    };
  }
  
  // Identify slow API calls
  Object.entries(results.apiEndpoints).forEach(([endpoint, data]) => {
    if (data.responseTime > 300) {
      results.recommendations.push({
        type: 'api',
        endpoint,
        issue: 'Slow API response',
        recommendation: `Consider implementing caching for ${endpoint}`
      });
    }
    
    if (data.size > 50 && !endpoint.includes('summary')) {
      results.recommendations.push({
        type: 'api',
        endpoint,
        issue: 'Large response payload',
        recommendation: `Consider implementing pagination or response filtering for ${endpoint}`
      });
    }
  });
};

/**
 * Analyzes bundle size
 * @param {Object} results - Results object to update
 */
const analyzeBundleSize = (results) => {
  // This would normally use webpack bundle analyzer data
  // For now, we'll just add placeholder data
  
  results.bundleSize = {
    total: 1250, // Simulated total size in KB
    chunks: {
      main: 450,
      vendors: 650,
      charts: 150
    },
    largeModules: [
      { name: 'chart.js', size: 120 },
      { name: 'moment', size: 70 },
      { name: '@mui/material', size: 180 }
    ]
  };
  
  // Identify large bundles
  if (results.bundleSize.total > 1000) {
    results.recommendations.push({
      type: 'bundle',
      issue: 'Large bundle size',
      recommendation: 'Implement code splitting and lazy loading for routes'
    });
  }
  
  results.bundleSize.largeModules.forEach(module => {
    if (module.size > 100) {
      results.recommendations.push({
        type: 'bundle',
        module: module.name,
        issue: 'Large dependency',
        recommendation: `Consider using a lighter alternative for ${module.name} or implement dynamic imports`
      });
    }
  });
};

/**
 * Generates optimization recommendations
 * @param {Object} results - Results object to update
 */
const generateRecommendations = (results) => {
  // Add general recommendations based on collected metrics
  
  // Check for LCP issues
  if (results.metrics.LCP > 2500) {
    results.recommendations.push({
      type: 'metric',
      metric: 'LCP',
      issue: 'Slow Largest Contentful Paint',
      recommendation: 'Optimize critical rendering path, consider server-side rendering or prerendering'
    });
  }
  
  // Check for slow initial load
  if (results.metrics.domInteractive > 3000) {
    results.recommendations.push({
      type: 'metric',
      metric: 'TTI',
      issue: 'Slow Time to Interactive',
      recommendation: 'Reduce JavaScript execution time, consider code splitting'
    });
  }
  
  // Add React-specific recommendations
  results.recommendations.push({
    type: 'react',
    issue: 'Potential unnecessary re-renders',
    recommendation: 'Use React.memo for functional components and implement shouldComponentUpdate for class components'
  });
  
  results.recommendations.push({
    type: 'react',
    issue: 'Expensive calculations on each render',
    recommendation: 'Use useMemo and useCallback hooks to memoize expensive calculations and callbacks'
  });
  
  // Add data fetching recommendations
  results.recommendations.push({
    type: 'data',
    issue: 'Multiple API calls on page load',
    recommendation: 'Implement data prefetching and caching strategies'
  });
  
  // Add bundle optimization recommendations
  results.recommendations.push({
    type: 'bundle',
    issue: 'Large JavaScript bundles',
    recommendation: 'Implement code splitting by route and dynamic imports for heavy components'
  });
};

/**
 * Formats the audit results for display
 * @param {Object} results - Audit results
 * @returns {String} Formatted results
 */
export const formatAuditResults = (results) => {
  let output = '# Performance Audit Results\n\n';
  output += `Timestamp: ${results.timestamp}\n\n`;
  
  // Format metrics
  output += '## Core Web Vitals\n\n';
  output += '| Metric | Value | Status |\n';
  output += '|--------|-------|--------|\n';
  
  Object.entries(results.metrics).forEach(([metric, value]) => {
    let status = '✅ Good';
    
    if (metric === 'FCP' && value > 1800) status = '⚠️ Needs Improvement';
    if (metric === 'LCP' && value > 2500) status = '❌ Poor';
    if (metric === 'FID' && value > 100) status = '❌ Poor';
    if (metric === 'CLS' && value > 0.1) status = '⚠️ Needs Improvement';
    if (metric === 'TTI' && value > 3500) status = '❌ Poor';
    
    const metricName = METRICS[metric] || metric;
    output += `| ${metricName} | ${Math.round(value)}ms | ${status} |\n`;
  });
  
  // Format recommendations
  output += '\n## Recommendations\n\n';
  
  results.recommendations.forEach((rec, index) => {
    output += `### ${index + 1}. ${rec.issue}\n\n`;
    output += `**Recommendation:** ${rec.recommendation}\n\n`;
    
    if (rec.component) {
      output += `**Component:** ${rec.component}\n\n`;
    }
    
    if (rec.endpoint) {
      output += `**API Endpoint:** ${rec.endpoint}\n\n`;
    }
    
    if (rec.metric) {
      output += `**Metric:** ${rec.metric}\n\n`;
    }
  });
  
  return output;
};

export default {
  runPerformanceAudit,
  formatAuditResults
};
