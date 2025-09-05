import axios from 'axios';
import { API_BASE_URL } from '../config';

const API_URL = `${API_BASE_URL}/api/v1/visualization`;

/**
 * Service for fetching visualization data from the backend API
 */
export const visualizationService = {
  /**
   * Get time series data for insider trades
   * @param {Object} filters - Filters for the data
   * @returns {Promise<Object>} - Time series data
   */
  getTimeSeriesData: async (filters = {}) => {
    try {
      const response = await axios.post(`${API_URL}/time-series`, filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching time series data:', error);
      throw error;
    }
  },

  /**
   * Get sector distribution data
   * @param {Object} filters - Filters for the data
   * @returns {Promise<Object>} - Sector distribution data
   */
  getSectorDistribution: async (filters = {}) => {
    try {
      const response = await axios.post(`${API_URL}/sector-distribution`, filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching sector distribution data:', error);
      throw error;
    }
  },

  /**
   * Get insider activity data
   * @param {Object} filters - Filters for the data
   * @returns {Promise<Object>} - Insider activity data
   */
  getInsiderActivity: async (filters = {}) => {
    try {
      const response = await axios.post(`${API_URL}/insider-activity`, filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching insider activity data:', error);
      throw error;
    }
  },

  /**
   * Get company trade summary
   * @param {Object} filters - Filters for the data
   * @returns {Promise<Array>} - Company trade summary data
   */
  getCompanyTradeSummary: async (filters = {}) => {
    try {
      const response = await axios.post(`${API_URL}/company-summary`, filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching company trade summary:', error);
      throw error;
    }
  },

  /**
   * Get trading volume data
   * @param {Object} filters - Filters for the data
   * @returns {Promise<Object>} - Trading volume data
   */
  getTradingVolumeData: async (filters = {}) => {
    try {
      const response = await axios.post(`${API_URL}/trading-volume`, filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching trading volume data:', error);
      throw error;
    }
  }
};
