/**
 * Watchlist Service
 * 
 * Provides functions for managing user watchlists for companies and insiders
 */

import axios from 'axios';

/**
 * Get all watchlists for the current user
 * @returns {Promise} Promise resolving to watchlist data
 */
export const getUserWatchlists = async () => {
  try {
    const response = await axios.get('/api/v1/watchlists');
    return response.data;
  } catch (error) {
    console.error('Error fetching watchlists:', error);
    throw error;
  }
};

/**
 * Get a specific watchlist by ID
 * @param {string} watchlistId - ID of the watchlist to retrieve
 * @returns {Promise} Promise resolving to watchlist data
 */
export const getWatchlistById = async (watchlistId) => {
  try {
    const response = await axios.get(`/api/v1/watchlists/${watchlistId}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Create a new watchlist
 * @param {Object} watchlistData - Watchlist data including name and description
 * @returns {Promise} Promise resolving to created watchlist
 */
export const createWatchlist = async (watchlistData) => {
  try {
    const response = await axios.post('/api/v1/watchlists', watchlistData);
    return response.data;
  } catch (error) {
    console.error('Error creating watchlist:', error);
    throw error;
  }
};

/**
 * Update an existing watchlist
 * @param {string} watchlistId - ID of the watchlist to update
 * @param {Object} watchlistData - Updated watchlist data
 * @returns {Promise} Promise resolving to updated watchlist
 */
export const updateWatchlist = async (watchlistId, watchlistData) => {
  try {
    const response = await axios.put(`/api/v1/watchlists/${watchlistId}`, watchlistData);
    return response.data;
  } catch (error) {
    console.error(`Error updating watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Delete a watchlist
 * @param {string} watchlistId - ID of the watchlist to delete
 * @returns {Promise} Promise resolving to deletion status
 */
export const deleteWatchlist = async (watchlistId) => {
  try {
    const response = await axios.delete(`/api/v1/watchlists/${watchlistId}`);
    return response.data;
  } catch (error) {
    console.error(`Error deleting watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Add a company to a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @param {Object} companyData - Company data to add (ticker, name)
 * @returns {Promise} Promise resolving to updated watchlist
 */
export const addCompanyToWatchlist = async (watchlistId, companyData) => {
  try {
    const response = await axios.post(`/api/v1/watchlists/${watchlistId}/companies`, companyData);
    return response.data;
  } catch (error) {
    console.error(`Error adding company to watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Remove a company from a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @param {string} companyId - ID of the company to remove
 * @returns {Promise} Promise resolving to updated watchlist
 */
export const removeCompanyFromWatchlist = async (watchlistId, companyId) => {
  try {
    const response = await axios.delete(`/api/v1/watchlists/${watchlistId}/companies/${companyId}`);
    return response.data;
  } catch (error) {
    console.error(`Error removing company ${companyId} from watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Add an insider to a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @param {Object} insiderData - Insider data to add (id, name)
 * @returns {Promise} Promise resolving to updated watchlist
 */
export const addInsiderToWatchlist = async (watchlistId, insiderData) => {
  try {
    const response = await axios.post(`/api/v1/watchlists/${watchlistId}/insiders`, insiderData);
    return response.data;
  } catch (error) {
    console.error(`Error adding insider to watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Remove an insider from a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @param {string} insiderId - ID of the insider to remove
 * @returns {Promise} Promise resolving to updated watchlist
 */
export const removeInsiderFromWatchlist = async (watchlistId, insiderId) => {
  try {
    const response = await axios.delete(`/api/v1/watchlists/${watchlistId}/insiders/${insiderId}`);
    return response.data;
  } catch (error) {
    console.error(`Error removing insider ${insiderId} from watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Get all companies in a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @returns {Promise} Promise resolving to list of companies
 */
export const getWatchlistCompanies = async (watchlistId) => {
  try {
    const response = await axios.get(`/api/v1/watchlists/${watchlistId}/companies`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching companies for watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Get all insiders in a watchlist
 * @param {string} watchlistId - ID of the watchlist
 * @returns {Promise} Promise resolving to list of insiders
 */
export const getWatchlistInsiders = async (watchlistId) => {
  try {
    const response = await axios.get(`/api/v1/watchlists/${watchlistId}/insiders`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching insiders for watchlist ${watchlistId}:`, error);
    throw error;
  }
};

/**
 * Check if a company is in any user watchlist
 * @param {string} ticker - Company ticker symbol
 * @returns {Promise<boolean>} Promise resolving to boolean indicating if company is watched
 */
export const isCompanyWatched = async (ticker) => {
  try {
    const response = await axios.get(`/api/v1/watchlists/check/company/${ticker}`);
    return response.data.isWatched;
  } catch (error) {
    console.error(`Error checking if company ${ticker} is watched:`, error);
    return false;
  }
};

/**
 * Check if an insider is in any user watchlist
 * @param {string} insiderId - Insider ID
 * @returns {Promise<boolean>} Promise resolving to boolean indicating if insider is watched
 */
export const isInsiderWatched = async (insiderId) => {
  try {
    const response = await axios.get(`/api/v1/watchlists/check/insider/${insiderId}`);
    return response.data.isWatched;
  } catch (error) {
    console.error(`Error checking if insider ${insiderId} is watched:`, error);
    return false;
  }
};

/**
 * Get recent trades for all watched companies and insiders
 * @returns {Promise} Promise resolving to list of recent trades
 */
export const getWatchlistTrades = async () => {
  try {
    const response = await axios.get('/api/v1/watchlists/trades');
    return response.data;
  } catch (error) {
    console.error('Error fetching watchlist trades:', error);
    throw error;
  }
};

/**
 * Get alerts for all watched companies and insiders
 * @returns {Promise} Promise resolving to list of alerts
 */
export const getWatchlistAlerts = async () => {
  try {
    const response = await axios.get('/api/v1/watchlists/alerts');
    return response.data;
  } catch (error) {
    console.error('Error fetching watchlist alerts:', error);
    throw error;
  }
};
