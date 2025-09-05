import { createDynamicComponent } from '../../utils/dynamicImport';

// Dynamically import chart components to reduce initial bundle size
export const DynamicLineChart = createDynamicComponent(
  () => import('./LineChart').then(module => ({ default: module.LineChart }))
);

export const DynamicBarChart = createDynamicComponent(
  () => import('./BarChart').then(module => ({ default: module.BarChart }))
);

export const DynamicPieChart = createDynamicComponent(
  () => import('./PieChart').then(module => ({ default: module.PieChart }))
);

export const DynamicScatterChart = createDynamicComponent(
  () => import('./ScatterChart').then(module => ({ default: module.ScatterChart }))
);

export const DynamicCandlestickChart = createDynamicComponent(
  () => import('./CandlestickChart').then(module => ({ default: module.CandlestickChart }))
);

// Preload functions for components that might be needed soon
export const preloadLineChart = () => import('./LineChart');
export const preloadBarChart = () => import('./BarChart');
export const preloadPieChart = () => import('./PieChart');
export const preloadScatterChart = () => import('./ScatterChart');
export const preloadCandlestickChart = () => import('./CandlestickChart');
