/**
 * RealtimeUpdates.test.js
 * 
 * Tests for real-time updates in the anomalies alert system
 */

import React from 'react';
import { render, screen, act, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AnomaliesModule from '../modules/AnomaliesModule';
import mockAnomalies, { generateNewAnomaly } from '../mocks/anomaliesData';
import io from 'socket.io-client';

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
    // Add a function to trigger socket events for testing
    emitEvent: (event, data) => {
      // Find the callback for this event
      const calls = mockSocketOn.mock.calls;
      const eventCall = calls.find(call => call[0] === event);
      if (eventCall && typeof eventCall[1] === 'function') {
        // Call the callback with the data
        eventCall[1](data);
      }
    }
  };
});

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

describe('Real-time Updates', () => {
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
    jest.useFakeTimers();
  });
  
  afterEach(() => {
    jest.useRealTimers();
  });
  
  test('AnomaliesModule updates UI when new anomaly is received via WebSocket', async () => {
    // Render the component
    render(<AnomaliesModule />);
    
    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.queryByText('Loading...')).not.toBeInTheDocument();
    });
    
    // Check that initial anomalies are displayed
    expect(screen.getByText('Active Anomalies')).toBeInTheDocument();
    
    // Create a new anomaly
    const newAnomaly = {
      id: 'realtime-test-anomaly',
      type: 'PRICE_SPIKE',
      severity: 'CRITICAL',
      symbol: 'REALTIME',
      title: 'Realtime Test Anomaly',
      description: 'This is a test anomaly for real-time updates',
      timestamp: new Date().toISOString(),
      potentialImpact: 'Test impact',
      recommendedAction: 'Test action',
      actionUrl: null,
      read: false,
      dismissed: false
    };
    
    // Simulate receiving a new anomaly via WebSocket
    act(() => {
      const { emitEvent } = require('socket.io-client');
      emitEvent('anomaly', newAnomaly);
    });
    
    // Check that the new anomaly is displayed
    await waitFor(() => {
      expect(screen.getByText('REALTIME')).toBeInTheDocument();
      expect(screen.getByText('This is a test anomaly for real-time updates')).toBeInTheDocument();
    });
    
    // Check that a notification is displayed
    expect(document.querySelector('.anomaly-notification')).toBeInTheDocument();
  });
  
  test('AnomaliesModule updates UI when new anomaly is generated in mock mode', async () => {
    // Render the component
    render(<AnomaliesModule />);
    
    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.queryByText('Loading...')).not.toBeInTheDocument();
    });
    
    // Mock the random number generator to ensure a new anomaly is generated
    const originalMathRandom = Math.random;
    Math.random = jest.fn().mockReturnValue(0.1); // 0.1 < 0.2, so a new anomaly will be generated
    
    // Mock the generateNewAnomaly function to return a specific anomaly
    const mockGenerateNewAnomaly = jest.spyOn(require('../mocks/anomaliesData'), 'generateNewAnomaly');
    mockGenerateNewAnomaly.mockReturnValue({
      id: 'mock-test-anomaly',
      type: 'VOLUME_SURGE',
      severity: 'HIGH',
      symbol: 'MOCKTEST',
      title: 'Mock Test Anomaly',
      description: 'This is a test anomaly for mock real-time updates',
      timestamp: new Date().toISOString(),
      potentialImpact: 'Test impact',
      recommendedAction: 'Test action',
      actionUrl: null,
      read: false,
      dismissed: false
    });
    
    // Fast-forward time to trigger the interval
    act(() => {
      jest.advanceTimersByTime(30000); // 30 seconds
    });
    
    // Check that the new anomaly is displayed
    await waitFor(() => {
      expect(screen.getByText('MOCKTEST')).toBeInTheDocument();
      expect(screen.getByText('This is a test anomaly for mock real-time updates')).toBeInTheDocument();
    });
    
    // Check that a notification is displayed
    expect(document.querySelector('.anomaly-notification')).toBeInTheDocument();
    
    // Restore Math.random
    Math.random = originalMathRandom;
    mockGenerateNewAnomaly.mockRestore();
  });
  
  test('AnomaliesModule handles invalid anomaly data from WebSocket', async () => {
    // Render the component
    render(<AnomaliesModule />);
    
    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.queryByText('Loading...')).not.toBeInTheDocument();
    });
    
    // Create an invalid anomaly (missing required fields)
    const invalidAnomaly = {
      id: 'invalid-test-anomaly',
      symbol: 'INVALID',
      // Missing required fields: type, severity, description, timestamp
    };
    
    // Simulate receiving an invalid anomaly via WebSocket
    act(() => {
      const { emitEvent } = require('socket.io-client');
      emitEvent('anomaly', invalidAnomaly);
    });
    
    // Check that a validation warning is displayed
    await waitFor(() => {
      expect(screen.getByText('Data Validation Warning')).toBeInTheDocument();
    });
    
    // Check that the sanitized anomaly is displayed (with default values)
    await waitFor(() => {
      expect(screen.getByText('INVALID')).toBeInTheDocument();
    });
  });
  
  test('AnomaliesModule updates UI when anomaly is dismissed', async () => {
    // Render the component
    render(<AnomaliesModule />);
    
    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.queryByText('Loading...')).not.toBeInTheDocument();
    });
    
    // Create a new anomaly
    const newAnomaly = {
      id: 'dismiss-test-anomaly',
      type: 'PRICE_SPIKE',
      severity: 'CRITICAL',
      symbol: 'DISMISS',
      title: 'Dismiss Test Anomaly',
      description: 'This is a test anomaly for dismissal',
      timestamp: new Date().toISOString(),
      potentialImpact: 'Test impact',
      recommendedAction: 'Test action',
      actionUrl: null,
      read: false,
      dismissed: false
    };
    
    // Simulate receiving a new anomaly via WebSocket
    act(() => {
      const { emitEvent } = require('socket.io-client');
      emitEvent('anomaly', newAnomaly);
    });
    
    // Check that the new anomaly is displayed
    await waitFor(() => {
      expect(screen.getByText('DISMISS')).toBeInTheDocument();
    });
    
    // Find and click the close button on the notification
    const closeButtons = document.querySelectorAll('.btn-close');
    act(() => {
      closeButtons[0].click();
    });
    
    // Check that the notification is removed
    await waitFor(() => {
      expect(document.querySelector('.anomaly-notification')).not.toBeInTheDocument();
    });
  });
});
