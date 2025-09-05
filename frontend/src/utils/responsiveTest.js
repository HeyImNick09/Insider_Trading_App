/**
 * Responsive Design Test Utility
 * 
 * This utility helps test responsive design across different screen sizes
 * by simulating various device dimensions and checking component rendering.
 */

import { useMediaQuery } from '@mui/material';
import { useTheme } from '@mui/material/styles';

// Common device breakpoints for testing
export const deviceBreakpoints = {
  // Mobile devices
  mobileSmall: { width: 320, height: 568, name: 'Mobile Small (iPhone SE)' },
  mobileMedium: { width: 375, height: 667, name: 'Mobile Medium (iPhone 8)' },
  mobileLarge: { width: 414, height: 896, name: 'Mobile Large (iPhone 11 Pro Max)' },
  
  // Tablets
  tabletSmall: { width: 768, height: 1024, name: 'Tablet Small (iPad Mini)' },
  tabletLarge: { width: 1024, height: 1366, name: 'Tablet Large (iPad Pro)' },
  
  // Desktops
  laptopSmall: { width: 1280, height: 800, name: 'Laptop Small' },
  laptopLarge: { width: 1440, height: 900, name: 'Laptop Large' },
  desktop: { width: 1920, height: 1080, name: 'Desktop' },
};

/**
 * Hook to check if the current viewport matches a specific device breakpoint
 * @param {string} deviceKey - Key from deviceBreakpoints object
 * @returns {boolean} - Whether the current viewport matches the device dimensions
 */
export const useDeviceMatch = (deviceKey) => {
  const theme = useTheme();
  const device = deviceBreakpoints[deviceKey];
  
  if (!device) {
    console.error(`Device "${deviceKey}" not found in deviceBreakpoints`);
    return false;
  }
  
  // Check if current viewport width is less than or equal to device width
  return useMediaQuery(`(max-width:${device.width}px)`);
};

/**
 * Utility function to simulate different screen sizes in development
 * @param {HTMLElement} element - DOM element to resize
 * @param {string} deviceKey - Key from deviceBreakpoints object
 */
export const simulateScreenSize = (element, deviceKey) => {
  const device = deviceBreakpoints[deviceKey];
  
  if (!element || !device) {
    console.error('Invalid element or device key');
    return;
  }
  
  // Apply device dimensions to the element
  element.style.width = `${device.width}px`;
  element.style.height = `${device.height}px`;
  element.style.overflow = 'auto';
  element.style.resize = 'both';
  element.style.border = '2px dashed #ccc';
  
  // Add label to show current dimensions
  const label = document.createElement('div');
  label.style.position = 'absolute';
  label.style.top = '0';
  label.style.left = '0';
  label.style.background = 'rgba(0,0,0,0.7)';
  label.style.color = 'white';
  label.style.padding = '5px';
  label.style.fontSize = '12px';
  label.style.zIndex = '9999';
  label.textContent = `${device.name} (${device.width}x${device.height})`;
  
  element.appendChild(label);
  
  console.log(`Simulating ${device.name} with dimensions ${device.width}x${device.height}`);
};

/**
 * Component to display responsive design information during development
 */
export const ResponsiveInfo = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.between('sm', 'md'));
  const isDesktop = useMediaQuery(theme.breakpoints.up('md'));
  
  // Only show in development mode
  if (process.env.NODE_ENV !== 'development') {
    return null;
  }
  
  const getDeviceType = () => {
    if (isMobile) return 'Mobile';
    if (isTablet) return 'Tablet';
    return 'Desktop';
  };
  
  const styles = {
    container: {
      position: 'fixed',
      bottom: '10px',
      right: '10px',
      background: 'rgba(0,0,0,0.7)',
      color: 'white',
      padding: '8px 12px',
      borderRadius: '4px',
      fontSize: '12px',
      zIndex: 9999,
      userSelect: 'none',
    }
  };
  
  return (
    <div style={styles.container}>
      <div>Device: {getDeviceType()}</div>
      <div>Width: {window.innerWidth}px</div>
      <div>Height: {window.innerHeight}px</div>
      <div>
        Breakpoints: 
        {Object.entries(theme.breakpoints.values).map(([key, value]) => (
          <span key={key} style={{ 
            marginLeft: '5px',
            fontWeight: window.innerWidth >= value ? 'bold' : 'normal'
          }}>
            {key}
          </span>
        ))}
      </div>
    </div>
  );
};

export default {
  deviceBreakpoints,
  useDeviceMatch,
  simulateScreenSize,
  ResponsiveInfo
};
