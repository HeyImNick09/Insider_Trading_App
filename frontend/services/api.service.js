/**
 * API Service Layer
 * 
 * Centralized service for handling API requests with authentication,
 * request formatting, error handling, and retry logic.
 */

class ApiService {
    constructor() {
        this.baseUrl = 'http://localhost:8000';
        this.token = localStorage.getItem('auth_token') || null;
        this.maxRetries = 3;
    }

    /**
     * Set authentication token
     * @param {string} token - JWT token
     */
    setToken(token) {
        this.token = token;
        localStorage.setItem('auth_token', token);
    }

    /**
     * Clear authentication token
     */
    clearToken() {
        this.token = null;
        localStorage.removeItem('auth_token');
    }

    /**
     * Create headers with authentication
     * @returns {Object} - Headers object
     */
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        return headers;
    }

    /**
     * Handle API errors
     * @param {Response} response - Fetch response object
     * @returns {Promise} - Rejected promise with error details
     */
    async handleError(response) {
        let errorData = {};
        
        try {
            errorData = await response.json();
        } catch (e) {
            errorData = {
                status: response.status,
                message: response.statusText
            };
        }

        const error = new Error(errorData.message || 'API request failed');
        error.status = response.status;
        error.data = errorData;
        
        // Handle authentication errors
        if (response.status === 401) {
            this.clearToken();
            // Trigger authentication event for the app to handle
            window.dispatchEvent(new CustomEvent('auth:required'));
        }
        
        return Promise.reject(error);
    }

    /**
     * Make API request with retry logic
     * @param {string} endpoint - API endpoint
     * @param {Object} options - Fetch options
     * @param {number} retries - Number of retries left
     * @returns {Promise} - Promise with response data
     */
    async request(endpoint, options = {}, retries = this.maxRetries) {
        const url = `${this.baseUrl}${endpoint}`;
        
        const fetchOptions = {
            ...options,
            headers: {
                ...this.getHeaders(),
                ...(options.headers || {})
            }
        };

        try {
            const response = await fetch(url, fetchOptions);
            
            if (!response.ok) {
                throw await this.handleError(response);
            }
            
            // Check if response is empty
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }
            
            return await response.text();
        } catch (error) {
            // Retry logic for network errors or 5xx server errors
            if (retries > 0 && (error.name === 'TypeError' || (error.status && error.status >= 500))) {
                console.log(`Retrying request to ${endpoint}, ${retries} retries left`);
                // Exponential backoff
                const delay = 1000 * (this.maxRetries - retries + 1);
                await new Promise(resolve => setTimeout(resolve, delay));
                return this.request(endpoint, options, retries - 1);
            }
            
            throw error;
        }
    }

    /**
     * GET request
     * @param {string} endpoint - API endpoint
     * @param {Object} params - Query parameters
     * @returns {Promise} - Promise with response data
     */
    async get(endpoint, params = {}) {
        const queryString = Object.keys(params).length > 0
            ? `?${new URLSearchParams(params).toString()}`
            : '';
            
        return this.request(`${endpoint}${queryString}`, {
            method: 'GET'
        });
    }

    /**
     * POST request
     * @param {string} endpoint - API endpoint
     * @param {Object} data - Request body
     * @returns {Promise} - Promise with response data
     */
    async post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    /**
     * PUT request
     * @param {string} endpoint - API endpoint
     * @param {Object} data - Request body
     * @returns {Promise} - Promise with response data
     */
    async put(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    /**
     * DELETE request
     * @param {string} endpoint - API endpoint
     * @returns {Promise} - Promise with response data
     */
    async delete(endpoint) {
        return this.request(endpoint, {
            method: 'DELETE'
        });
    }
}

// Create singleton instance
const apiService = new ApiService();

// Expose API service
export default apiService;
