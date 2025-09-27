/**
 * WebSocket Service
 * 
 * Handles real-time data connections with automatic reconnection,
 * message queuing, and event-based subscription system.
 */

class WebSocketService {
    constructor() {
        this.socket = null;
        this.baseUrl = 'ws://localhost:8000/ws';
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectInterval = 1000;
        this.subscriptions = new Map();
        this.messageQueue = [];
        this.connected = false;
        this.reconnecting = false;
        this.listeners = new Map();
    }

    /**
     * Initialize WebSocket connection
     * @param {string} token - Authentication token
     */
    connect(token = null) {
        if (this.socket && (this.connected || this.reconnecting)) {
            console.log('WebSocket already connected or reconnecting');
            return;
        }

        const url = token ? `${this.baseUrl}?token=${token}` : this.baseUrl;
        
        try {
            this.socket = new WebSocket(url);
            
            this.socket.onopen = this.handleOpen.bind(this);
            this.socket.onclose = this.handleClose.bind(this);
            this.socket.onerror = this.handleError.bind(this);
            this.socket.onmessage = this.handleMessage.bind(this);
            
            console.log('WebSocket connecting...');
        } catch (error) {
            console.error('WebSocket connection error:', error);
            this.scheduleReconnect();
        }
    }

    /**
     * Handle WebSocket open event
     */
    handleOpen() {
        console.log('WebSocket connected');
        this.connected = true;
        this.reconnecting = false;
        this.reconnectAttempts = 0;
        
        // Process any queued messages
        this.processQueue();
        
        // Resubscribe to channels
        this.resubscribe();
        
        // Dispatch connection event
        this.dispatchEvent('connection', { status: 'connected' });
    }

    /**
     * Handle WebSocket close event
     * @param {Event} event - Close event
     */
    handleClose(event) {
        this.connected = false;
        console.log(`WebSocket disconnected: ${event.code} ${event.reason}`);
        
        // Dispatch disconnection event
        this.dispatchEvent('connection', { status: 'disconnected', code: event.code });
        
        // Attempt to reconnect if not closed cleanly
        if (event.code !== 1000) {
            this.scheduleReconnect();
        }
    }

    /**
     * Handle WebSocket error event
     * @param {Event} error - Error event
     */
    handleError(error) {
        console.error('WebSocket error:', error);
        this.dispatchEvent('error', { error });
    }

    /**
     * Handle incoming WebSocket messages
     * @param {MessageEvent} event - Message event
     */
    handleMessage(event) {
        try {
            const data = JSON.parse(event.data);
            
            // Check if message has a channel
            if (data.channel) {
                this.dispatchEvent(data.channel, data.payload);
            } else {
                this.dispatchEvent('message', data);
            }
        } catch (error) {
            console.error('Error parsing WebSocket message:', error);
        }
    }

    /**
     * Schedule reconnection attempt
     */
    scheduleReconnect() {
        if (this.reconnecting || this.reconnectAttempts >= this.maxReconnectAttempts) {
            if (this.reconnectAttempts >= this.maxReconnectAttempts) {
                console.error('Maximum reconnection attempts reached');
                this.dispatchEvent('connection', { 
                    status: 'failed', 
                    reason: 'Maximum reconnection attempts reached' 
                });
            }
            return;
        }
        
        this.reconnecting = true;
        this.reconnectAttempts++;
        
        const delay = this.reconnectInterval * Math.pow(1.5, this.reconnectAttempts - 1);
        console.log(`Scheduling reconnect attempt ${this.reconnectAttempts} in ${delay}ms`);
        
        setTimeout(() => {
            console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
            this.connect();
        }, delay);
    }

    /**
     * Send message to WebSocket server
     * @param {Object} data - Message data
     * @returns {boolean} - Success status
     */
    send(data) {
        if (!this.connected) {
            // Queue message for later
            this.messageQueue.push(data);
            console.log('WebSocket not connected, message queued');
            return false;
        }
        
        try {
            this.socket.send(JSON.stringify(data));
            return true;
        } catch (error) {
            console.error('Error sending WebSocket message:', error);
            return false;
        }
    }

    /**
     * Process queued messages
     */
    processQueue() {
        if (this.messageQueue.length === 0) {
            return;
        }
        
        console.log(`Processing ${this.messageQueue.length} queued messages`);
        
        while (this.messageQueue.length > 0) {
            const message = this.messageQueue.shift();
            this.send(message);
        }
    }

    /**
     * Subscribe to a data channel
     * @param {string} channel - Channel name
     * @param {Object} params - Subscription parameters
     */
    subscribe(channel, params = {}) {
        this.subscriptions.set(channel, params);
        
        if (this.connected) {
            this.send({
                action: 'subscribe',
                channel,
                params
            });
        }
    }

    /**
     * Unsubscribe from a data channel
     * @param {string} channel - Channel name
     */
    unsubscribe(channel) {
        if (this.subscriptions.has(channel)) {
            this.subscriptions.delete(channel);
            
            if (this.connected) {
                this.send({
                    action: 'unsubscribe',
                    channel
                });
            }
        }
    }

    /**
     * Resubscribe to all channels
     */
    resubscribe() {
        if (this.subscriptions.size === 0) {
            return;
        }
        
        console.log(`Resubscribing to ${this.subscriptions.size} channels`);
        
        this.subscriptions.forEach((params, channel) => {
            this.send({
                action: 'subscribe',
                channel,
                params
            });
        });
    }

    /**
     * Add event listener
     * @param {string} event - Event name
     * @param {Function} callback - Event callback
     */
    addEventListener(event, callback) {
        if (!this.listeners.has(event)) {
            this.listeners.set(event, new Set());
        }
        
        this.listeners.get(event).add(callback);
    }

    /**
     * Remove event listener
     * @param {string} event - Event name
     * @param {Function} callback - Event callback
     */
    removeEventListener(event, callback) {
        if (this.listeners.has(event)) {
            this.listeners.get(event).delete(callback);
        }
    }

    /**
     * Dispatch event to listeners
     * @param {string} event - Event name
     * @param {Object} data - Event data
     */
    dispatchEvent(event, data) {
        if (this.listeners.has(event)) {
            this.listeners.get(event).forEach(callback => {
                try {
                    callback(data);
                } catch (error) {
                    console.error(`Error in ${event} event listener:`, error);
                }
            });
        }
    }

    /**
     * Close WebSocket connection
     */
    disconnect() {
        if (this.socket) {
            this.socket.close(1000, 'User disconnected');
            this.connected = false;
            this.reconnecting = false;
        }
    }
}

// Create singleton instance
const websocketService = new WebSocketService();

// Expose WebSocket service
export default websocketService;
