/**
 * AnomaliesApiService.js
 * 
 * Service for handling API requests and WebSocket connections related to market anomalies.
 * Provides methods for fetching, filtering, and managing anomaly data.
 */

import axios from 'axios';
import { io } from 'socket.io-client';

class AnomaliesApiService {
  constructor() {
    this.baseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000';
    this.apiClient = axios.create({
      baseURL: `${this.baseUrl}/api/v1`,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    // Add request interceptor for authentication
    this.apiClient.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );
    
    // Add response interceptor for error handling
    this.apiClient.interceptors.response.use(
      (response) => response,
      (error) => {
        // Handle specific error cases
        if (error.response) {
          // Server responded with non-2xx status
          if (error.response.status === 401) {
            // Unauthorized - token expired or invalid
            localStorage.removeItem('auth_token');
            window.location.href = '/login';
          }
        }
        return Promise.reject(error);
      }
    );
    
    // WebSocket connection
    this.socket = null;
    this.socketConnected = false;
    this.socketListeners = new Map();
  }
  
  /**
   * Initialize WebSocket connection for real-time anomaly updates
   * @returns {Promise<boolean>} Connection success status
   */
  async initializeWebSocket() {
    return new Promise((resolve) => {
      if (this.socket && this.socketConnected) {
        resolve(true);
        return;
      }
      
      const wsUrl = process.env.REACT_APP_WS_URL || this.baseUrl;
      
      this.socket = io(wsUrl, {
        path: '/ws/anomalies',
        reconnectionAttempts: 5,
        reconnectionDelay: 1000,
        auth: {
          token: localStorage.getItem('auth_token'),
        },
      });
      
      this.socket.on('connect', () => {
        console.log('Connected to anomalies WebSocket');
        this.socketConnected = true;
        resolve(true);
      });
      
      this.socket.on('disconnect', (reason) => {
        console.log('Disconnected from anomalies WebSocket:', reason);
        this.socketConnected = false;
      });
      
      this.socket.on('connect_error', (error) => {
        console.error('WebSocket connection error:', error);
        resolve(false);
      });
    });
  }
  
  /**
   * Subscribe to anomaly events
   * @param {string} event Event name
   * @param {Function} callback Callback function
   */
  subscribeToAnomalyEvents(event, callback) {
    if (!this.socket) {
      this.initializeWebSocket().then(() => {
        this.socket.on(event, callback);
        this.socketListeners.set(event, callback);
      });
    } else {
      this.socket.on(event, callback);
      this.socketListeners.set(event, callback);
    }
  }
  
  /**
   * Unsubscribe from anomaly events
   * @param {string} event Event name
   */
  unsubscribeFromAnomalyEvents(event) {
    if (this.socket && this.socketListeners.has(event)) {
      const callback = this.socketListeners.get(event);
      this.socket.off(event, callback);
      this.socketListeners.delete(event);
    }
  }
  
  /**
   * Disconnect WebSocket
   */
  disconnectWebSocket() {
    if (this.socket) {
      this.socket.disconnect();
      this.socketConnected = false;
    }
  }
  
  /**
   * Get all anomalies
   * @param {Object} filters Optional filters
   * @returns {Promise<Array>} Anomalies data
   */
  async getAnomalies(filters = {}) {
    try {
      const params = new URLSearchParams();
      
      // Add filters to query params
      Object.entries(filters).forEach(([key, value]) => {
        if (Array.isArray(value)) {
          value.forEach((val) => params.append(`${key}[]`, val));
        } else if (value !== undefined && value !== null) {
          params.append(key, value);
        }
      });
      
      const response = await this.apiClient.get('/anomalies', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching anomalies:', error);
      throw error;
    }
  }
  
  /**
   * Get anomaly by ID
   * @param {string} id Anomaly ID
   * @returns {Promise<Object>} Anomaly data
   */
  async getAnomalyById(id) {
    try {
      const response = await this.apiClient.get(`/anomalies/${id}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching anomaly ${id}:`, error);
      throw error;
    }
  }
  
  /**
   * Dismiss an anomaly
   * @param {string} id Anomaly ID
   * @returns {Promise<Object>} Response data
   */
  async dismissAnomaly(id) {
    try {
      const response = await this.apiClient.post(`/anomalies/${id}/dismiss`);
      return response.data;
    } catch (error) {
      console.error(`Error dismissing anomaly ${id}:`, error);
      throw error;
    }
  }
  
  /**
   * Snooze an anomaly
   * @param {string} id Anomaly ID
   * @param {number|string} duration Snooze duration in minutes or 'Today'
   * @returns {Promise<Object>} Response data
   */
  async snoozeAnomaly(id, duration) {
    try {
      const response = await this.apiClient.post(`/anomalies/${id}/snooze`, { duration });
      return response.data;
    } catch (error) {
      console.error(`Error snoozing anomaly ${id}:`, error);
      throw error;
    }
  }
  
  /**
   * Get anomaly statistics
   * @returns {Promise<Object>} Statistics data
   */
  async getAnomalyStatistics() {
    try {
      const response = await this.apiClient.get('/anomalies/statistics');
      return response.data;
    } catch (error) {
      console.error('Error fetching anomaly statistics:', error);
      throw error;
    }
  }
  
  /**
   * Update user anomaly preferences
   * @param {Object} preferences User preferences
   * @returns {Promise<Object>} Updated preferences
   */
  async updateAnomalyPreferences(preferences) {
    try {
      const response = await this.apiClient.put('/anomalies/preferences', preferences);
      return response.data;
    } catch (error) {
      console.error('Error updating anomaly preferences:', error);
      throw error;
    }
  }
  
  /**
   * Get user anomaly preferences
   * @returns {Promise<Object>} User preferences
   */
  async getAnomalyPreferences() {
    try {
      const response = await this.apiClient.get('/anomalies/preferences');
      return response.data;
    } catch (error) {
      console.error('Error fetching anomaly preferences:', error);
      throw error;
    }
  }
  
  /**
   * Get anomaly types
   * @returns {Promise<Object>} Anomaly types
   */
  async getAnomalyTypes() {
    try {
      const response = await this.apiClient.get('/anomalies/types');
      return response.data;
    } catch (error) {
      console.error('Error fetching anomaly types:', error);
      throw error;
    }
  }
}

// Create singleton instance
const anomaliesApiService = new AnomaliesApiService();

export default anomaliesApiService;
