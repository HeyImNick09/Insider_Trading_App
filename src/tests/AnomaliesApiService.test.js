/**
 * AnomaliesApiService.test.js
 * 
 * Automated tests for the AnomaliesApiService
 */

import axios from 'axios';
import io from 'socket.io-client';
import anomaliesApiService from '../services/AnomaliesApiService';
import mockAnomalies from '../mocks/anomaliesData';

// Mock axios
jest.mock('axios');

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

describe('AnomaliesApiService', () => {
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
    
    // Mock axios create to return a mock instance
    axios.create.mockReturnValue({
      get: jest.fn(),
      post: jest.fn(),
      put: jest.fn(),
      delete: jest.fn(),
      interceptors: {
        request: { use: jest.fn() },
        response: { use: jest.fn() },
      },
    });
  });
  
  test('initializes with correct base URL', () => {
    // Reset the module to test initialization
    jest.resetModules();
    const anomaliesApiService = require('../services/AnomaliesApiService').default;
    
    expect(axios.create).toHaveBeenCalledWith(expect.objectContaining({
      baseURL: expect.stringContaining('/api/v1'),
      timeout: expect.any(Number),
      headers: expect.objectContaining({
        'Content-Type': 'application/json',
      }),
    }));
  });
  
  test('adds auth token to requests when available', () => {
    // Setup
    const token = 'test-token';
    localStorageMock.setItem('auth_token', token);
    
    // Reset the module to test initialization with token
    jest.resetModules();
    const anomaliesApiService = require('../services/AnomaliesApiService').default;
    
    // Get the request interceptor callback
    const requestInterceptor = axios.create().interceptors.request.use.mock.calls[0][0];
    
    // Create a mock config object
    const mockConfig = { headers: {} };
    
    // Call the interceptor
    const result = requestInterceptor(mockConfig);
    
    // Verify the token was added
    expect(result.headers.Authorization).toBe(`Bearer ${token}`);
  });
  
  test('handles 401 responses by redirecting to login', () => {
    // Setup
    const token = 'test-token';
    localStorageMock.setItem('auth_token', token);
    
    // Reset the module to test initialization
    jest.resetModules();
    const anomaliesApiService = require('../services/AnomaliesApiService').default;
    
    // Get the response interceptor error callback
    const responseErrorInterceptor = axios.create().interceptors.response.use.mock.calls[0][1];
    
    // Create a mock error with 401 status
    const mockError = {
      response: {
        status: 401,
      },
    };
    
    // Mock window.location.href
    const originalLocation = window.location;
    delete window.location;
    window.location = { href: '' };
    
    // Call the interceptor and catch the rejection
    responseErrorInterceptor(mockError).catch(() => {});
    
    // Verify token was removed and redirect happened
    expect(localStorageMock.removeItem).toHaveBeenCalledWith('auth_token');
    expect(window.location.href).toBe('/login');
    
    // Restore window.location
    window.location = originalLocation;
  });
  
  test('getAnomalies calls the correct endpoint', async () => {
    // Setup
    const mockResponse = { data: mockAnomalies };
    anomaliesApiService.apiClient.get.mockResolvedValue(mockResponse);
    
    // Call the method
    const result = await anomaliesApiService.getAnomalies();
    
    // Verify the endpoint was called
    expect(anomaliesApiService.apiClient.get).toHaveBeenCalledWith('/anomalies', expect.any(Object));
    
    // Verify the result
    expect(result).toBe(mockAnomalies);
  });
  
  test('getAnomalies with filters adds query parameters', async () => {
    // Setup
    const mockResponse = { data: mockAnomalies };
    anomaliesApiService.apiClient.get.mockResolvedValue(mockResponse);
    
    const filters = {
      severity: ['CRITICAL', 'HIGH'],
      type: 'PRICE_SPIKE',
      symbol: 'AAPL',
    };
    
    // Call the method
    await anomaliesApiService.getAnomalies(filters);
    
    // Verify the endpoint was called with params
    expect(anomaliesApiService.apiClient.get).toHaveBeenCalledWith(
      '/anomalies',
      expect.objectContaining({
        params: expect.any(URLSearchParams),
      })
    );
    
    // Get the params from the call
    const params = anomaliesApiService.apiClient.get.mock.calls[0][1].params;
    
    // Verify the params were set correctly
    expect(params.getAll('severity[]')).toEqual(['CRITICAL', 'HIGH']);
    expect(params.get('type')).toBe('PRICE_SPIKE');
    expect(params.get('symbol')).toBe('AAPL');
  });
  
  test('getAnomalyById calls the correct endpoint', async () => {
    // Setup
    const anomalyId = 'test-id';
    const mockAnomaly = { ...mockAnomalies[0], id: anomalyId };
    const mockResponse = { data: mockAnomaly };
    anomaliesApiService.apiClient.get.mockResolvedValue(mockResponse);
    
    // Call the method
    const result = await anomaliesApiService.getAnomalyById(anomalyId);
    
    // Verify the endpoint was called
    expect(anomaliesApiService.apiClient.get).toHaveBeenCalledWith(`/anomalies/${anomalyId}`);
    
    // Verify the result
    expect(result).toBe(mockAnomaly);
  });
  
  test('dismissAnomaly calls the correct endpoint', async () => {
    // Setup
    const anomalyId = 'test-id';
    const mockResponse = { data: { success: true } };
    anomaliesApiService.apiClient.post.mockResolvedValue(mockResponse);
    
    // Call the method
    const result = await anomaliesApiService.dismissAnomaly(anomalyId);
    
    // Verify the endpoint was called
    expect(anomaliesApiService.apiClient.post).toHaveBeenCalledWith(`/anomalies/${anomalyId}/dismiss`);
    
    // Verify the result
    expect(result).toEqual({ success: true });
  });
  
  test('snoozeAnomaly calls the correct endpoint with duration', async () => {
    // Setup
    const anomalyId = 'test-id';
    const duration = 15;
    const mockResponse = { data: { success: true } };
    anomaliesApiService.apiClient.post.mockResolvedValue(mockResponse);
    
    // Call the method
    const result = await anomaliesApiService.snoozeAnomaly(anomalyId, duration);
    
    // Verify the endpoint was called
    expect(anomaliesApiService.apiClient.post).toHaveBeenCalledWith(
      `/anomalies/${anomalyId}/snooze`,
      { duration }
    );
    
    // Verify the result
    expect(result).toEqual({ success: true });
  });
  
  test('updateAnomalyPreferences calls the correct endpoint with preferences', async () => {
    // Setup
    const preferences = {
      enabledTypes: ['PRICE_SPIKE', 'VOLUME_SURGE'],
      minSeverity: 'MEDIUM',
    };
    const mockResponse = { data: preferences };
    anomaliesApiService.apiClient.put.mockResolvedValue(mockResponse);
    
    // Call the method
    const result = await anomaliesApiService.updateAnomalyPreferences(preferences);
    
    // Verify the endpoint was called
    expect(anomaliesApiService.apiClient.put).toHaveBeenCalledWith(
      '/anomalies/preferences',
      preferences
    );
    
    // Verify the result
    expect(result).toEqual(preferences);
  });
  
  test('initializeWebSocket creates a socket connection', async () => {
    // Call the method
    await anomaliesApiService.initializeWebSocket();
    
    // Verify socket.io was called
    expect(io).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({
        path: '/ws/anomalies',
        reconnectionAttempts: expect.any(Number),
        reconnectionDelay: expect.any(Number),
      })
    );
    
    // Verify event handlers were set up
    const { mockSocketOn } = require('socket.io-client');
    expect(mockSocketOn).toHaveBeenCalledWith('connect', expect.any(Function));
    expect(mockSocketOn).toHaveBeenCalledWith('disconnect', expect.any(Function));
    expect(mockSocketOn).toHaveBeenCalledWith('connect_error', expect.any(Function));
  });
  
  test('subscribeToAnomalyEvents adds event listener to socket', async () => {
    // Setup
    const event = 'anomaly';
    const callback = jest.fn();
    
    // Initialize WebSocket first
    await anomaliesApiService.initializeWebSocket();
    
    // Call the method
    anomaliesApiService.subscribeToAnomalyEvents(event, callback);
    
    // Verify event listener was added
    const { mockSocketOn } = require('socket.io-client');
    expect(mockSocketOn).toHaveBeenCalledWith(event, callback);
  });
  
  test('unsubscribeFromAnomalyEvents removes event listener from socket', async () => {
    // Setup
    const event = 'anomaly';
    const callback = jest.fn();
    
    // Initialize WebSocket first
    await anomaliesApiService.initializeWebSocket();
    
    // Subscribe first
    anomaliesApiService.subscribeToAnomalyEvents(event, callback);
    
    // Call the method
    anomaliesApiService.unsubscribeFromAnomalyEvents(event);
    
    // Verify event listener was removed
    const { mockSocketOff } = require('socket.io-client');
    expect(mockSocketOff).toHaveBeenCalledWith(event, callback);
  });
  
  test('disconnectWebSocket disconnects the socket', async () => {
    // Initialize WebSocket first
    await anomaliesApiService.initializeWebSocket();
    
    // Call the method
    anomaliesApiService.disconnectWebSocket();
    
    // Verify socket was disconnected
    const { mockSocketDisconnect } = require('socket.io-client');
    expect(mockSocketDisconnect).toHaveBeenCalled();
  });
});
