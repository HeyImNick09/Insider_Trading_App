/**
 * ResponsiveDesign.test.js
 * 
 * Tests for responsive design across different viewport sizes
 */

import React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import AnomaliesModule from '../modules/AnomaliesModule';
import AnomaliesAlertSystem from '../components/anomalies/AnomaliesAlertSystem';
import AlertNotification from '../components/anomalies/AlertNotification';
import AlertConfiguration from '../components/anomalies/AlertConfiguration';
import mockAnomalies from '../mocks/anomaliesData';

// Mock axios for API calls
jest.mock('axios', () => ({
  create: jest.fn(() => ({
    get: jest.fn().mockResolvedValue({ data: mockAnomalies }),
    post: jest.fn().mockResolvedValue({ data: { success: true } }),
    put: jest.fn().mockResolvedValue({ data: {} }),
    interceptors: {
      request: { use: jest.fn() },
      response: { use: jest.fn() },
    },
  })),
}));

// Mock socket.io-client
jest.mock('socket.io-client', () => {
  const mockSocketOn = jest.fn();
  const mockSocketOff = jest.fn();
  const mockSocketEmit = jest.fn();
  const mockSocketDisconnect = jest.fn();
  
  const mockSocket = {
    on: mockSocketOn,
    off: mockSocketOff,
    emit: mockSocketEmit,
    disconnect: mockSocketDisconnect,
  };
  
  return {
    __esModule: true,
    default: jest.fn(() => mockSocket),
    mockSocketOn,
    mockSocketOff,
    mockSocketEmit,
    mockSocketDisconnect,
    mockSocket,
  };
});

// Define viewport sizes for testing
const VIEWPORT_SIZES = {
  MOBILE: { width: 375, height: 667 },  // iPhone 8
  TABLET: { width: 768, height: 1024 }, // iPad
  DESKTOP: { width: 1280, height: 800 }, // Standard desktop
  LARGE_DESKTOP: { width: 1920, height: 1080 }, // Large desktop/monitor
};

// Helper function to set viewport size
const setViewportSize = (width, height) => {
  Object.defineProperty(window, 'innerWidth', { writable: true, configurable: true, value: width });
  Object.defineProperty(window, 'innerHeight', { writable: true, configurable: true, value: height });
  window.dispatchEvent(new Event('resize'));
};

describe('Responsive Design Tests', () => {
  // Mock localStorage
  const localStorageMock = (() => {
    let store = {};
    return {
      getItem: jest.fn(key => store[key] || null),
      setItem: jest.fn((key, value) => {
        store[key] = value.toString();
      }),
      removeItem: jest.fn(key => {
        delete store[key];
      }),
      clear: jest.fn(() => {
        store = {};
      }),
    };
  })();
  
  Object.defineProperty(window, 'localStorage', {
    value: localStorageMock,
  });
  
  beforeEach(() => {
    jest.clearAllMocks();
    localStorageMock.clear();
    
    // Reset viewport to desktop default
    setViewportSize(VIEWPORT_SIZES.DESKTOP.width, VIEWPORT_SIZES.DESKTOP.height);
  });
  
  describe('AnomaliesAlertSystem Component', () => {
    const mockOnRefresh = jest.fn();
    const mockOnConfigChange = jest.fn();
    
    test('renders correctly on mobile viewport', () => {
      // Set viewport to mobile size
      setViewportSize(VIEWPORT_SIZES.MOBILE.width, VIEWPORT_SIZES.MOBILE.height);
      
      // Render the component
      const { container } = render(
        <AnomaliesAlertSystem 
          anomalies={mockAnomalies.slice(0, 3)} 
          loading={false} 
          error={null}
          onRefresh={mockOnRefresh}
          onConfigChange={mockOnConfigChange}
        />
      );
      
      // Check that the component adapts to mobile viewport
      expect(container.querySelector('.anomalies-alert-system')).toBeInTheDocument();
      
      // On mobile, buttons should stack or have appropriate sizing
      const buttons = container.querySelectorAll('button');
      buttons.forEach(button => {
        // Check that buttons have appropriate sizing for mobile
        const computedStyle = window.getComputedStyle(button);
        const buttonWidth = parseFloat(computedStyle.width);
        
        // Buttons should not overflow the viewport
        expect(buttonWidth).toBeLessThanOrEqual(VIEWPORT_SIZES.MOBILE.width);
      });
    });
    
    test('renders correctly on tablet viewport', () => {
      // Set viewport to tablet size
      setViewportSize(VIEWPORT_SIZES.TABLET.width, VIEWPORT_SIZES.TABLET.height);
      
      // Render the component
      const { container } = render(
        <AnomaliesAlertSystem 
          anomalies={mockAnomalies.slice(0, 3)} 
          loading={false} 
          error={null}
          onRefresh={mockOnRefresh}
          onConfigChange={mockOnConfigChange}
        />
      );
      
      // Check that the component adapts to tablet viewport
      expect(container.querySelector('.anomalies-alert-system')).toBeInTheDocument();
      
      // Anomaly cards should be properly sized for tablet
      const anomalyCards = container.querySelectorAll('.anomaly-card');
      anomalyCards.forEach(card => {
        const computedStyle = window.getComputedStyle(card);
        const cardWidth = parseFloat(computedStyle.width);
        
        // Cards should not overflow the viewport
        expect(cardWidth).toBeLessThanOrEqual(VIEWPORT_SIZES.TABLET.width);
      });
    });
    
    test('renders correctly on desktop viewport', () => {
      // Set viewport to desktop size
      setViewportSize(VIEWPORT_SIZES.DESKTOP.width, VIEWPORT_SIZES.DESKTOP.height);
      
      // Render the component
      const { container } = render(
        <AnomaliesAlertSystem 
          anomalies={mockAnomalies.slice(0, 3)} 
          loading={false} 
          error={null}
          onRefresh={mockOnRefresh}
          onConfigChange={mockOnConfigChange}
        />
      );
      
      // Check that the component adapts to desktop viewport
      expect(container.querySelector('.anomalies-alert-system')).toBeInTheDocument();
      
      // On desktop, buttons should be side by side
      const configButton = screen.getByText('Configure Alerts');
      const refreshButton = screen.getByText('Refresh');
      
      // Both buttons should be visible
      expect(configButton).toBeVisible();
      expect(refreshButton).toBeVisible();
    });
  });
  
  describe('AlertNotification Component', () => {
    // Sample notifications for testing
    const notifications = [
      {
        id: 'notification-1',
        severity: 'CRITICAL',
        symbol: 'AAPL',
        title: 'Critical Alert for AAPL',
        description: 'Unusual price movement detected',
        timestamp: new Date().toISOString(),
        potentialImpact: 'May lead to short-term volatility',
        actionUrl: '/analysis/AAPL'
      }
    ];
    
    const mockOnDismiss = jest.fn();
    const mockOnSnooze = jest.fn();
    const mockOnAction = jest.fn();
    
    test('renders correctly on mobile viewport', () => {
      // Set viewport to mobile size
      setViewportSize(VIEWPORT_SIZES.MOBILE.width, VIEWPORT_SIZES.MOBILE.height);
      
      // Render the component
      const { container } = render(
        <AlertNotification 
          notifications={notifications} 
          onDismiss={mockOnDismiss}
          onSnooze={mockOnSnooze}
          onAction={mockOnAction}
          position="top-end"
        />
      );
      
      // Check that notifications are properly sized for mobile
      const notificationElements = container.querySelectorAll('.anomaly-notification');
      notificationElements.forEach(notification => {
        const computedStyle = window.getComputedStyle(notification);
        const notificationWidth = parseFloat(computedStyle.width);
        
        // Notifications should not overflow the viewport
        expect(notificationWidth).toBeLessThanOrEqual(VIEWPORT_SIZES.MOBILE.width);
      });
    });
    
    test('renders correctly on tablet viewport', () => {
      // Set viewport to tablet size
      setViewportSize(VIEWPORT_SIZES.TABLET.width, VIEWPORT_SIZES.TABLET.height);
      
      // Render the component
      render(
        <AlertNotification 
          notifications={notifications} 
          onDismiss={mockOnDismiss}
          onSnooze={mockOnSnooze}
          onAction={mockOnAction}
          position="top-end"
        />
      );
      
      // Check that notification content is visible
      expect(screen.getByText('Critical Alert for AAPL')).toBeVisible();
      expect(screen.getByText('Unusual price movement detected')).toBeVisible();
    });
    
    test('renders correctly on desktop viewport', () => {
      // Set viewport to desktop size
      setViewportSize(VIEWPORT_SIZES.DESKTOP.width, VIEWPORT_SIZES.DESKTOP.height);
      
      // Render the component
      render(
        <AlertNotification 
          notifications={notifications} 
          onDismiss={mockOnDismiss}
          onSnooze={mockOnSnooze}
          onAction={mockOnAction}
          position="top-end"
        />
      );
      
      // Check that action buttons are visible
      expect(screen.getByText('Snooze')).toBeVisible();
      expect(screen.getByText('Take Action')).toBeVisible();
    });
  });
  
  describe('AlertConfiguration Component', () => {
    // Mock data for testing
    const mockAnomalyTypes = {
      PRICE_SPIKE: 'Unusual price movement',
      VOLUME_SURGE: 'Abnormal trading volume',
    };
    
    const mockSeverityLevels = {
      CRITICAL: { label: 'Critical', color: '#dc3545', badge: 'danger' },
      HIGH: { label: 'High', color: '#fd7e14', badge: 'warning' },
      MEDIUM: { label: 'Medium', color: '#ffc107', badge: 'warning' },
      LOW: { label: 'Low', color: '#0dcaf0', badge: 'info' }
    };
    
    const mockConfig = {
      enabledTypes: ['PRICE_SPIKE'],
      minSeverity: 'MEDIUM',
      notificationMethod: 'both',
      autoRefresh: true,
      emailFrequency: 'immediate',
      soundEnabled: true,
      desktopNotifications: true,
      customSymbols: ['AAPL']
    };
    
    const mockOnSave = jest.fn();
    const mockOnHide = jest.fn();
    
    test('renders correctly on mobile viewport', () => {
      // Set viewport to mobile size
      setViewportSize(VIEWPORT_SIZES.MOBILE.width, VIEWPORT_SIZES.MOBILE.height);
      
      // Render the component
      render(
        <AlertConfiguration 
          show={true}
          onHide={mockOnHide}
          config={mockConfig}
          onSave={mockOnSave}
          anomalyTypes={mockAnomalyTypes}
          severityLevels={mockSeverityLevels}
        />
      );
      
      // Check that the modal is properly sized for mobile
      const modalDialog = document.querySelector('.modal-dialog');
      expect(modalDialog).toBeInTheDocument();
      
      // Form controls should be stacked on mobile
      const formGroups = document.querySelectorAll('.form-group');
      formGroups.forEach(group => {
        const computedStyle = window.getComputedStyle(group);
        const groupWidth = parseFloat(computedStyle.width);
        
        // Form groups should not overflow the viewport
        expect(groupWidth).toBeLessThanOrEqual(VIEWPORT_SIZES.MOBILE.width);
      });
    });
    
    test('renders correctly on tablet viewport', () => {
      // Set viewport to tablet size
      setViewportSize(VIEWPORT_SIZES.TABLET.width, VIEWPORT_SIZES.TABLET.height);
      
      // Render the component
      render(
        <AlertConfiguration 
          show={true}
          onHide={mockOnHide}
          config={mockConfig}
          onSave={mockOnSave}
          anomalyTypes={mockAnomalyTypes}
          severityLevels={mockSeverityLevels}
        />
      );
      
      // Check that the modal is properly sized for tablet
      const modalDialog = document.querySelector('.modal-dialog');
      expect(modalDialog).toBeInTheDocument();
      
      // Check that form elements are visible
      expect(screen.getByText('Configure Anomaly Alerts')).toBeVisible();
      expect(screen.getByText('Minimum Severity')).toBeVisible();
    });
    
    test('renders correctly on desktop viewport', () => {
      // Set viewport to desktop size
      setViewportSize(VIEWPORT_SIZES.DESKTOP.width, VIEWPORT_SIZES.DESKTOP.height);
      
      // Render the component
      render(
        <AlertConfiguration 
          show={true}
          onHide={mockOnHide}
          config={mockConfig}
          onSave={mockOnSave}
          anomalyTypes={mockAnomalyTypes}
          severityLevels={mockSeverityLevels}
        />
      );
      
      // Check that the modal is properly sized for desktop
      const modalDialog = document.querySelector('.modal-dialog');
      expect(modalDialog).toBeInTheDocument();
      
      // Check that form sections are laid out in columns on desktop
      const modalBody = document.querySelector('.modal-body');
      const rows = modalBody.querySelectorAll('.row');
      expect(rows.length).toBeGreaterThan(0);
    });
  });
  
  describe('AnomaliesModule Integration', () => {
    test('renders correctly on mobile viewport', async () => {
      // Set viewport to mobile size
      setViewportSize(VIEWPORT_SIZES.MOBILE.width, VIEWPORT_SIZES.MOBILE.height);
      
      // Render the component
      const { container } = render(<AnomaliesModule />);
      
      // Check that the module adapts to mobile viewport
      expect(container.querySelector('.anomalies-module')).toBeInTheDocument();
      
      // Check that tab navigation is visible
      const tabNav = container.querySelector('.nav-tabs');
      expect(tabNav).toBeInTheDocument();
      
      // On mobile, tabs should be properly sized
      const tabs = tabNav.querySelectorAll('.nav-link');
      tabs.forEach(tab => {
        const computedStyle = window.getComputedStyle(tab);
        const tabWidth = parseFloat(computedStyle.width);
        
        // Tabs should not overflow the viewport
        expect(tabWidth).toBeLessThanOrEqual(VIEWPORT_SIZES.MOBILE.width / tabs.length);
      });
    });
    
    test('renders correctly on tablet viewport', () => {
      // Set viewport to tablet size
      setViewportSize(VIEWPORT_SIZES.TABLET.width, VIEWPORT_SIZES.TABLET.height);
      
      // Render the component
      const { container } = render(<AnomaliesModule />);
      
      // Check that the module adapts to tablet viewport
      expect(container.querySelector('.anomalies-module')).toBeInTheDocument();
      
      // Container should use fluid layout on tablet
      const fluidContainer = container.querySelector('.container-fluid');
      expect(fluidContainer).toBeInTheDocument();
    });
    
    test('renders correctly on desktop viewport', () => {
      // Set viewport to desktop size
      setViewportSize(VIEWPORT_SIZES.DESKTOP.width, VIEWPORT_SIZES.DESKTOP.height);
      
      // Render the component
      const { container } = render(<AnomaliesModule />);
      
      // Check that the module adapts to desktop viewport
      expect(container.querySelector('.anomalies-module')).toBeInTheDocument();
      
      // Container should use fluid layout on desktop
      const fluidContainer = container.querySelector('.container-fluid');
      expect(fluidContainer).toBeInTheDocument();
    });
    
    test('renders correctly on large desktop viewport', () => {
      // Set viewport to large desktop size
      setViewportSize(VIEWPORT_SIZES.LARGE_DESKTOP.width, VIEWPORT_SIZES.LARGE_DESKTOP.height);
      
      // Render the component
      const { container } = render(<AnomaliesModule />);
      
      // Check that the module adapts to large desktop viewport
      expect(container.querySelector('.anomalies-module')).toBeInTheDocument();
      
      // Container should use fluid layout on large desktop
      const fluidContainer = container.querySelector('.container-fluid');
      expect(fluidContainer).toBeInTheDocument();
    });
  });
});
