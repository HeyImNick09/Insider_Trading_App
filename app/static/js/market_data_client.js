/**
 * Market Data WebSocket Client
 * 
 * This module provides a client-side interface for connecting to the market data WebSocket API
 * and handling real-time market data updates.
 */

class MarketDataClient {
    /**
     * Create a new MarketDataClient
     * @param {string} baseUrl - The base URL of the API (e.g., 'http://localhost:8000')
     * @param {string} token - The JWT authentication token
     */
    constructor(baseUrl, token) {
        this.baseUrl = baseUrl;
        this.token = token;
        this.ws = null;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 1000;
        
        // Callbacks
        this.onQuoteCallbacks = [];
        this.onTradeCallbacks = [];
        this.onBarCallbacks = [];
        this.onStatusCallbacks = [];
        this.onConnectCallbacks = [];
        this.onDisconnectCallbacks = [];
        this.onErrorCallbacks = [];
        
        // Subscriptions
        this.subscriptions = new Map();
    }
    
    /**
     * Connect to the WebSocket server
     * @returns {Promise<boolean>} - True if connected successfully
     */
    async connect() {
        if (this.isConnected) {
            return true;
        }
        
        return new Promise((resolve, reject) => {
            try {
                const wsUrl = `${this.baseUrl.replace('http', 'ws')}/api/v1/market-data/ws?token=${this.token}`;
                this.ws = new WebSocket(wsUrl);
                
                this.ws.onopen = () => {
                    console.log('Connected to market data WebSocket');
                    this.isConnected = true;
                    this.reconnectAttempts = 0;
                    
                    // Notify connect callbacks
                    this._notifyCallbacks(this.onConnectCallbacks, {});
                    
                    // Resubscribe to all subscriptions
                    this._resubscribeAll();
                    
                    resolve(true);
                };
                
                this.ws.onclose = (event) => {
                    console.log('Disconnected from market data WebSocket', event);
                    this.isConnected = false;
                    
                    // Notify disconnect callbacks
                    this._notifyCallbacks(this.onDisconnectCallbacks, { code: event.code, reason: event.reason });
                    
                    // Attempt to reconnect
                    this._reconnect();
                    
                    if (!this.isConnected) {
                        reject(new Error('Failed to connect to WebSocket'));
                    }
                };
                
                this.ws.onerror = (error) => {
                    console.error('WebSocket error:', error);
                    
                    // Notify error callbacks
                    this._notifyCallbacks(this.onErrorCallbacks, { error });
                    
                    reject(error);
                };
                
                this.ws.onmessage = (event) => {
                    try {
                        const data = JSON.parse(event.data);
                        this._handleMessage(data);
                    } catch (error) {
                        console.error('Error parsing WebSocket message:', error);
                    }
                };
            } catch (error) {
                console.error('Error connecting to WebSocket:', error);
                reject(error);
            }
        });
    }
    
    /**
     * Disconnect from the WebSocket server
     */
    disconnect() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
            this.isConnected = false;
        }
    }
    
    /**
     * Subscribe to market data for a symbol
     * @param {string} sourceId - The market data source ID
     * @param {string} symbol - The symbol to subscribe to
     * @param {string} dataType - The data type (quote, trade, bar)
     * @param {string} frequency - The frequency for bars (e.g., 1m, 5m, 1h, 1d)
     * @returns {Promise<boolean>} - True if subscribed successfully
     */
    async subscribe(sourceId, symbol, dataType, frequency = null) {
        if (!this.isConnected) {
            await this.connect();
        }
        
        return new Promise((resolve, reject) => {
            try {
                const subscriptionKey = this._getSubscriptionKey(sourceId, symbol, dataType, frequency);
                
                // Check if already subscribed
                if (this.subscriptions.has(subscriptionKey)) {
                    resolve(true);
                    return;
                }
                
                // Create subscription message
                const message = {
                    action: 'subscribe',
                    source_id: sourceId,
                    symbol: symbol,
                    data_type: dataType
                };
                
                if (frequency) {
                    message.frequency = frequency;
                }
                
                // Store subscription
                this.subscriptions.set(subscriptionKey, message);
                
                // Send subscription message
                this.ws.send(JSON.stringify(message));
                
                // Resolve immediately, we'll get confirmation in the message handler
                resolve(true);
            } catch (error) {
                console.error('Error subscribing to market data:', error);
                reject(error);
            }
        });
    }
    
    /**
     * Unsubscribe from market data for a symbol
     * @param {string} sourceId - The market data source ID
     * @param {string} symbol - The symbol to unsubscribe from
     * @param {string} dataType - The data type (quote, trade, bar)
     * @param {string} frequency - The frequency for bars (e.g., 1m, 5m, 1h, 1d)
     * @returns {Promise<boolean>} - True if unsubscribed successfully
     */
    async unsubscribe(sourceId, symbol, dataType, frequency = null) {
        if (!this.isConnected) {
            return false;
        }
        
        try {
            const subscriptionKey = this._getSubscriptionKey(sourceId, symbol, dataType, frequency);
            
            // Check if subscribed
            if (!this.subscriptions.has(subscriptionKey)) {
                return true;
            }
            
            // Create unsubscription message
            const message = {
                action: 'unsubscribe',
                source_id: sourceId,
                symbol: symbol,
                data_type: dataType
            };
            
            if (frequency) {
                message.frequency = frequency;
            }
            
            // Remove subscription
            this.subscriptions.delete(subscriptionKey);
            
            // Send unsubscription message
            this.ws.send(JSON.stringify(message));
            
            return true;
        } catch (error) {
            console.error('Error unsubscribing from market data:', error);
            return false;
        }
    }
    
    /**
     * Register a callback for quote updates
     * @param {function} callback - The callback function
     */
    onQuote(callback) {
        this.onQuoteCallbacks.push(callback);
    }
    
    /**
     * Register a callback for trade updates
     * @param {function} callback - The callback function
     */
    onTrade(callback) {
        this.onTradeCallbacks.push(callback);
    }
    
    /**
     * Register a callback for bar updates
     * @param {function} callback - The callback function
     */
    onBar(callback) {
        this.onBarCallbacks.push(callback);
    }
    
    /**
     * Register a callback for status updates
     * @param {function} callback - The callback function
     */
    onStatus(callback) {
        this.onStatusCallbacks.push(callback);
    }
    
    /**
     * Register a callback for connect events
     * @param {function} callback - The callback function
     */
    onConnect(callback) {
        this.onConnectCallbacks.push(callback);
    }
    
    /**
     * Register a callback for disconnect events
     * @param {function} callback - The callback function
     */
    onDisconnect(callback) {
        this.onDisconnectCallbacks.push(callback);
    }
    
    /**
     * Register a callback for error events
     * @param {function} callback - The callback function
     */
    onError(callback) {
        this.onErrorCallbacks.push(callback);
    }
    
    /**
     * Handle a WebSocket message
     * @param {object} data - The message data
     * @private
     */
    _handleMessage(data) {
        const messageType = data.type;
        
        switch (messageType) {
            case 'quote':
                this._notifyCallbacks(this.onQuoteCallbacks, data.data);
                break;
            
            case 'trade':
                this._notifyCallbacks(this.onTradeCallbacks, data.data);
                break;
            
            case 'bar':
                this._notifyCallbacks(this.onBarCallbacks, data.data);
                break;
            
            case 'status':
                this._notifyCallbacks(this.onStatusCallbacks, data.data);
                break;
            
            case 'subscription':
                console.log('Subscription confirmed:', data.data);
                break;
            
            case 'unsubscription':
                console.log('Unsubscription confirmed:', data.data);
                break;
            
            case 'error':
                console.error('WebSocket error:', data.message);
                this._notifyCallbacks(this.onErrorCallbacks, { message: data.message });
                break;
            
            default:
                console.log('Unknown message type:', messageType, data);
        }
    }
    
    /**
     * Notify callbacks with data
     * @param {Array<function>} callbacks - The callbacks to notify
     * @param {object} data - The data to pass to the callbacks
     * @private
     */
    _notifyCallbacks(callbacks, data) {
        for (const callback of callbacks) {
            try {
                callback(data);
            } catch (error) {
                console.error('Error in callback:', error);
            }
        }
    }
    
    /**
     * Attempt to reconnect to the WebSocket server
     * @private
     */
    _reconnect() {
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
            console.error('Max reconnect attempts reached');
            return;
        }
        
        this.reconnectAttempts++;
        const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);
        
        console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
        
        setTimeout(() => {
            console.log('Attempting to reconnect...');
            this.connect().catch((error) => {
                console.error('Reconnect failed:', error);
            });
        }, delay);
    }
    
    /**
     * Resubscribe to all subscriptions
     * @private
     */
    _resubscribeAll() {
        for (const [key, subscription] of this.subscriptions.entries()) {
            console.log('Resubscribing to:', subscription);
            this.ws.send(JSON.stringify(subscription));
        }
    }
    
    /**
     * Get a unique key for a subscription
     * @param {string} sourceId - The market data source ID
     * @param {string} symbol - The symbol
     * @param {string} dataType - The data type
     * @param {string} frequency - The frequency
     * @returns {string} - The subscription key
     * @private
     */
    _getSubscriptionKey(sourceId, symbol, dataType, frequency) {
        return `${sourceId}:${symbol}:${dataType}:${frequency || 'null'}`;
    }
}

// Export the MarketDataClient class
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { MarketDataClient };
} else {
    window.MarketDataClient = MarketDataClient;
}
