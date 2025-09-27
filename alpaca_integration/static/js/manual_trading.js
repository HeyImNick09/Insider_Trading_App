/**
 * Manual Trading JavaScript for Insider Trading App - Alpaca Paper Trading Integration
 * Handles order placement, quote fetching, and account information
 */

// API endpoints
const API_BASE_URL = '/api/v1/paper-trading';
const ENDPOINTS = {
    STATUS: `${API_BASE_URL}/status`,
    ACCOUNT: `${API_BASE_URL}/account`,
    ORDERS: `${API_BASE_URL}/orders`,
    POSITIONS: `${API_BASE_URL}/positions`,
    QUOTE: `${API_BASE_URL}/quote`,
    TRADE: `${API_BASE_URL}/trade`,
};

// Global variables
let apiKey = localStorage.getItem('api_key') || '';
let orderConfirmationModal = null;
let currentQuote = null;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Check if API key is set
    if (!apiKey) {
        promptForApiKey();
    }
    
    // Initialize Bootstrap modal
    orderConfirmationModal = new bootstrap.Modal(document.getElementById('order-confirmation-modal'));
    
    // Set up event listeners
    setupEventListeners();
    
    // Load initial data
    loadAccountInfo();
    loadOpenOrders();
    loadOrderHistory();
    
    // Check market status
    checkMarketStatus();
});

/**
 * Prompt user for API key
 */
function promptForApiKey() {
    const key = prompt('Please enter your API key:');
    if (key) {
        apiKey = key;
        localStorage.setItem('api_key', apiKey);
    }
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Order form submission
    document.getElementById('order-form').addEventListener('submit', function(e) {
        e.preventDefault();
        showOrderConfirmation();
    });
    
    // Get quote button
    document.getElementById('get-quote').addEventListener('click', function() {
        const symbol = document.getElementById('symbol').value.trim().toUpperCase();
        if (symbol) {
            getQuote(symbol);
        } else {
            showNotification('Please enter a valid symbol', 'warning');
        }
    });
    
    // Order type change
    document.getElementById('order-type').addEventListener('change', updateOrderForm);
    
    // Risk management toggle
    document.getElementById('use-risk-management').addEventListener('change', function() {
        document.getElementById('risk-management-container').style.display = 
            this.checked ? 'block' : 'none';
    });
    
    // Form input changes for order preview
    const formInputs = document.querySelectorAll('#order-form input, #order-form select');
    formInputs.forEach(input => {
        input.addEventListener('change', updateOrderPreview);
        input.addEventListener('input', updateOrderPreview);
    });
    
    // Confirm order button
    document.getElementById('confirm-order').addEventListener('click', placeOrder);
    
    // Refresh buttons
    document.getElementById('refresh-account').addEventListener('click', loadAccountInfo);
    document.getElementById('refresh-orders').addEventListener('click', loadOpenOrders);
    document.getElementById('refresh-history').addEventListener('click', loadOrderHistory);
}

/**
 * Update order form based on order type
 */
function updateOrderForm() {
    const orderType = document.getElementById('order-type').value;
    const limitPriceContainer = document.getElementById('limit-price-container');
    const stopPriceContainer = document.getElementById('stop-price-container');
    
    // Hide all price fields first
    limitPriceContainer.style.display = 'none';
    stopPriceContainer.style.display = 'none';
    
    // Show relevant price fields based on order type
    switch (orderType) {
        case 'limit':
            limitPriceContainer.style.display = 'block';
            break;
        case 'stop':
            stopPriceContainer.style.display = 'block';
            break;
        case 'stop_limit':
            limitPriceContainer.style.display = 'block';
            stopPriceContainer.style.display = 'block';
            break;
    }
    
    // Update order preview
    updateOrderPreview();
}

/**
 * Update order preview
 */
function updateOrderPreview() {
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    const orderType = document.getElementById('order-type').value;
    const side = document.querySelector('input[name="side"]:checked').value;
    const quantity = document.getElementById('quantity').value;
    const timeInForce = document.getElementById('time-in-force').value;
    
    if (!symbol || !quantity) {
        document.getElementById('order-preview').innerHTML = 
            '<p class="mb-1">Please fill out the order form to see a preview.</p>';
        return;
    }
    
    let previewHtml = `
        <p class="mb-1"><strong>${side.toUpperCase()} ${quantity} ${symbol}</strong></p>
        <p class="mb-1">Order Type: ${orderType.toUpperCase()}</p>
        <p class="mb-1">Time in Force: ${timeInForce.toUpperCase()}</p>
    `;
    
    // Add price information based on order type
    switch (orderType) {
        case 'limit':
            const limitPrice = document.getElementById('limit-price').value;
            if (limitPrice) {
                previewHtml += `<p class="mb-1">Limit Price: $${limitPrice}</p>`;
            }
            break;
        case 'stop':
            const stopPrice = document.getElementById('stop-price').value;
            if (stopPrice) {
                previewHtml += `<p class="mb-1">Stop Price: $${stopPrice}</p>`;
            }
            break;
        case 'stop_limit':
            const stopLimitPrice = document.getElementById('stop-price').value;
            const limitStopPrice = document.getElementById('limit-price').value;
            if (stopLimitPrice) {
                previewHtml += `<p class="mb-1">Stop Price: $${stopLimitPrice}</p>`;
            }
            if (limitStopPrice) {
                previewHtml += `<p class="mb-1">Limit Price: $${limitStopPrice}</p>`;
            }
            break;
    }
    
    // Add risk management information if enabled
    if (document.getElementById('use-risk-management').checked) {
        const stopLossPercent = document.getElementById('stop-loss-percent').value;
        const takeProfitPercent = document.getElementById('take-profit-percent').value;
        
        previewHtml += `
            <p class="mb-1">Stop Loss: ${stopLossPercent}%</p>
            <p class="mb-1">Take Profit: ${takeProfitPercent}%</p>
        `;
    }
    
    // Add estimated cost if we have a quote
    if (currentQuote && quantity) {
        const price = side === 'buy' ? currentQuote.ask_price : currentQuote.bid_price;
        const estimatedCost = price * quantity;
        previewHtml += `<p class="mb-1">Estimated Cost: $${estimatedCost.toFixed(2)}</p>`;
    }
    
    document.getElementById('order-preview').innerHTML = previewHtml;
}

/**
 * Show order confirmation modal
 */
function showOrderConfirmation() {
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    const orderType = document.getElementById('order-type').value;
    const side = document.querySelector('input[name="side"]:checked').value;
    const quantity = document.getElementById('quantity').value;
    const timeInForce = document.getElementById('time-in-force').value;
    
    // Validate required fields
    if (!symbol || !quantity) {
        showNotification('Please fill out all required fields', 'warning');
        return;
    }
    
    // Validate price fields based on order type
    if (orderType === 'limit' || orderType === 'stop_limit') {
        const limitPrice = document.getElementById('limit-price').value;
        if (!limitPrice) {
            showNotification('Please enter a limit price', 'warning');
            return;
        }
    }
    
    if (orderType === 'stop' || orderType === 'stop_limit') {
        const stopPrice = document.getElementById('stop-price').value;
        if (!stopPrice) {
            showNotification('Please enter a stop price', 'warning');
            return;
        }
    }
    
    // Build confirmation message
    let confirmationHtml = `
        <div class="alert alert-warning">
            <p class="mb-1">You are about to place the following order:</p>
        </div>
        <div class="card mb-3">
            <div class="card-body">
                <h5 class="card-title">${side.toUpperCase()} ${quantity} ${symbol}</h5>
                <p class="mb-1">Order Type: ${orderType.toUpperCase()}</p>
                <p class="mb-1">Time in Force: ${timeInForce.toUpperCase()}</p>
    `;
    
    // Add price information based on order type
    switch (orderType) {
        case 'limit':
            const limitPrice = document.getElementById('limit-price').value;
            confirmationHtml += `<p class="mb-1">Limit Price: $${limitPrice}</p>`;
            break;
        case 'stop':
            const stopPrice = document.getElementById('stop-price').value;
            confirmationHtml += `<p class="mb-1">Stop Price: $${stopPrice}</p>`;
            break;
        case 'stop_limit':
            const stopLimitPrice = document.getElementById('stop-price').value;
            const limitStopPrice = document.getElementById('limit-price').value;
            confirmationHtml += `
                <p class="mb-1">Stop Price: $${stopLimitPrice}</p>
                <p class="mb-1">Limit Price: $${limitStopPrice}</p>
            `;
            break;
    }
    
    // Add risk management information if enabled
    if (document.getElementById('use-risk-management').checked) {
        const stopLossPercent = document.getElementById('stop-loss-percent').value;
        const takeProfitPercent = document.getElementById('take-profit-percent').value;
        
        confirmationHtml += `
            <p class="mb-1">Stop Loss: ${stopLossPercent}%</p>
            <p class="mb-1">Take Profit: ${takeProfitPercent}%</p>
        `;
    }
    
    // Add estimated cost if we have a quote
    if (currentQuote && quantity) {
        const price = side === 'buy' ? currentQuote.ask_price : currentQuote.bid_price;
        const estimatedCost = price * quantity;
        confirmationHtml += `<p class="mb-1">Estimated Cost: $${estimatedCost.toFixed(2)}</p>`;
    }
    
    confirmationHtml += `
            </div>
        </div>
        <div class="alert alert-info">
            <p class="mb-0">Please confirm that you want to place this order.</p>
        </div>
    `;
    
    // Set confirmation content and show modal
    document.getElementById('order-confirmation-content').innerHTML = confirmationHtml;
    orderConfirmationModal.show();
}

/**
 * Place order
 */
async function placeOrder() {
    // Hide modal
    orderConfirmationModal.hide();
    
    // Show loading notification
    showNotification('Placing order...', 'info');
    
    // Get order details
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    const orderType = document.getElementById('order-type').value;
    const side = document.querySelector('input[name="side"]:checked').value;
    const quantity = parseInt(document.getElementById('quantity').value);
    const timeInForce = document.getElementById('time-in-force').value;
    
    // Build order request
    const orderRequest = {
        symbol: symbol,
        qty: quantity,
        side: side,
        order_type: orderType,
        time_in_force: timeInForce
    };
    
    // Add price information based on order type
    if (orderType === 'limit' || orderType === 'stop_limit') {
        orderRequest.limit_price = parseFloat(document.getElementById('limit-price').value);
    }
    
    if (orderType === 'stop' || orderType === 'stop_limit') {
        orderRequest.stop_price = parseFloat(document.getElementById('stop-price').value);
    }
    
    // Add risk management if enabled
    if (document.getElementById('use-risk-management').checked) {
        orderRequest.risk_management = {
            stop_loss_percent: parseFloat(document.getElementById('stop-loss-percent').value) / 100,
            take_profit_percent: parseFloat(document.getElementById('take-profit-percent').value) / 100
        };
    }
    
    try {
        // Place order
        const response = await fetch(`${API_BASE_URL}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify(orderRequest)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to place order');
        }
        
        const orderData = await response.json();
        
        // Show success notification
        showNotification(`Order placed successfully: ${side.toUpperCase()} ${quantity} ${symbol}`, 'success');
        
        // Reset form
        document.getElementById('order-form').reset();
        document.getElementById('quote-container').style.display = 'none';
        document.getElementById('risk-management-container').style.display = 'none';
        document.getElementById('order-preview').innerHTML = 
            '<p class="mb-1">Please fill out the order form to see a preview.</p>';
        
        // Update order lists
        loadOpenOrders();
        loadAccountInfo();
        
        return orderData;
    } catch (error) {
        console.error('Error placing order:', error);
        showNotification(`Error placing order: ${error.message}`, 'danger');
    }
}

/**
 * Get quote for symbol
 * 
 * @param {string} symbol - Stock symbol
 */
async function getQuote(symbol) {
    try {
        // Show loading state
        document.getElementById('quote-container').style.display = 'block';
        document.getElementById('quote-symbol').textContent = symbol;
        document.getElementById('quote-bid').textContent = 'Loading...';
        document.getElementById('quote-ask').textContent = 'Loading...';
        document.getElementById('quote-last').textContent = 'Loading...';
        document.getElementById('quote-time').textContent = 'Loading...';
        
        // Fetch quote
        const response = await fetch(`${API_BASE_URL}/quote/${symbol}`, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to get quote for ${symbol}`);
        }
        
        const quoteData = await response.json();
        currentQuote = quoteData;
        
        // Update quote display
        document.getElementById('quote-bid').textContent = `$${quoteData.bid_price.toFixed(2)}`;
        document.getElementById('quote-ask').textContent = `$${quoteData.ask_price.toFixed(2)}`;
        document.getElementById('quote-last').textContent = `$${quoteData.last_price.toFixed(2)}`;
        
        // Format timestamp
        const quoteTime = new Date(quoteData.timestamp);
        document.getElementById('quote-time').textContent = quoteTime.toLocaleTimeString();
        
        // Update order preview
        updateOrderPreview();
        
        return quoteData;
    } catch (error) {
        console.error(`Error getting quote for ${symbol}:`, error);
        showNotification(`Error getting quote for ${symbol}`, 'danger');
        
        // Hide quote container
        document.getElementById('quote-container').style.display = 'none';
    }
}

/**
 * Load account information
 */
async function loadAccountInfo() {
    try {
        // Fetch account data
        const response = await fetch(ENDPOINTS.ACCOUNT, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load account information');
        }
        
        const accountData = await response.json();
        
        // Update account info display
        document.getElementById('account-portfolio-value').textContent = formatCurrency(accountData.portfolio_value);
        document.getElementById('account-cash').textContent = formatCurrency(accountData.cash);
        document.getElementById('account-buying-power').textContent = formatCurrency(accountData.buying_power);
        document.getElementById('account-equity').textContent = formatCurrency(accountData.equity);
        
        return accountData;
    } catch (error) {
        console.error('Error loading account information:', error);
        showNotification('Error loading account information', 'danger');
    }
}

/**
 * Load open orders
 */
async function loadOpenOrders() {
    try {
        // Fetch open orders
        const response = await fetch(`${ENDPOINTS.ORDERS}?status=open`, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load open orders');
        }
        
        const ordersData = await response.json();
        
        // Update orders table
        const tableBody = document.querySelector('#open-orders-table tbody');
        tableBody.innerHTML = '';
        
        if (ordersData.length === 0) {
            const row = document.createElement('tr');
            row.innerHTML = '<td colspan="6" class="text-center">No open orders</td>';
            tableBody.appendChild(row);
            return;
        }
        
        // Add orders to table
        ordersData.forEach(order => {
            const row = document.createElement('tr');
            
            // Determine status class
            let statusClass = '';
            if (order.status === 'filled') {
                statusClass = 'text-success';
            } else if (order.status === 'canceled' || order.status === 'rejected') {
                statusClass = 'text-danger';
            } else if (order.status === 'new' || order.status === 'accepted') {
                statusClass = 'text-primary';
            } else {
                statusClass = 'text-warning';
            }
            
            row.innerHTML = `
                <td>${order.symbol}</td>
                <td class="${order.side === 'buy' ? 'text-success' : 'text-danger'}">${order.side.toUpperCase()}</td>
                <td>${order.qty}</td>
                <td>${order.type.toUpperCase()}</td>
                <td class="${statusClass}">${order.status.toUpperCase()}</td>
                <td>
                    <button class="btn btn-sm btn-danger cancel-order" data-order-id="${order.id}">
                        Cancel
                    </button>
                </td>
            `;
            
            tableBody.appendChild(row);
        });
        
        // Add event listeners to cancel buttons
        document.querySelectorAll('.cancel-order').forEach(button => {
            button.addEventListener('click', async function() {
                const orderId = this.getAttribute('data-order-id');
                await cancelOrder(orderId);
            });
        });
        
        return ordersData;
    } catch (error) {
        console.error('Error loading open orders:', error);
        showNotification('Error loading open orders', 'danger');
    }
}

/**
 * Load order history
 */
async function loadOrderHistory() {
    try {
        // Fetch closed orders
        const response = await fetch(`${ENDPOINTS.ORDERS}?status=closed`, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load order history');
        }
        
        const ordersData = await response.json();
        
        // Update order history table
        const tableBody = document.querySelector('#order-history-table tbody');
        tableBody.innerHTML = '';
        
        if (ordersData.length === 0) {
            const row = document.createElement('tr');
            row.innerHTML = '<td colspan="6" class="text-center">No order history</td>';
            tableBody.appendChild(row);
            return;
        }
        
        // Add orders to table (limit to 10)
        ordersData.slice(0, 10).forEach(order => {
            const row = document.createElement('tr');
            
            // Format timestamp
            const createdDate = new Date(order.created_at);
            const formattedDate = createdDate.toLocaleString();
            
            // Determine status class
            let statusClass = '';
            if (order.status === 'filled') {
                statusClass = 'text-success';
            } else if (order.status === 'canceled' || order.status === 'rejected') {
                statusClass = 'text-danger';
            } else {
                statusClass = 'text-warning';
            }
            
            row.innerHTML = `
                <td>${order.symbol}</td>
                <td class="${order.side === 'buy' ? 'text-success' : 'text-danger'}">${order.side.toUpperCase()}</td>
                <td>${order.qty}</td>
                <td>${order.filled_avg_price ? '$' + parseFloat(order.filled_avg_price).toFixed(2) : 'N/A'}</td>
                <td class="${statusClass}">${order.status.toUpperCase()}</td>
                <td>${formattedDate}</td>
            `;
            
            tableBody.appendChild(row);
        });
        
        return ordersData;
    } catch (error) {
        console.error('Error loading order history:', error);
        showNotification('Error loading order history', 'danger');
    }
}

/**
 * Cancel order
 * 
 * @param {string} orderId - Order ID to cancel
 */
async function cancelOrder(orderId) {
    try {
        // Cancel order
        const response = await fetch(`${API_BASE_URL}/orders/${orderId}`, {
            method: 'DELETE',
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to cancel order');
        }
        
        // Show success notification
        showNotification('Order canceled successfully', 'success');
        
        // Reload open orders
        loadOpenOrders();
        
        return true;
    } catch (error) {
        console.error('Error canceling order:', error);
        showNotification('Error canceling order', 'danger');
        return false;
    }
}

/**
 * Check market status
 */
async function checkMarketStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/clock`, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to fetch market clock');
        }
        
        const clockData = await response.json();
        const marketStatusElement = document.getElementById('market-status');
        
        if (clockData.is_open) {
            marketStatusElement.innerHTML = '<i class="fas fa-circle text-success me-1"></i>Market Open';
        } else {
            marketStatusElement.innerHTML = '<i class="fas fa-circle text-danger me-1"></i>Market Closed';
            
            // Add next open time
            const nextOpen = new Date(clockData.next_open);
            marketStatusElement.innerHTML += ` (Opens ${nextOpen.toLocaleString()})`;
        }
    } catch (error) {
        console.error('Error checking market status:', error);
    }
}

/**
 * Format currency value
 * 
 * @param {number} value - Value to format
 * @returns {string} - Formatted currency string
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

/**
 * Show notification
 * 
 * @param {string} message - Notification message
 * @param {string} type - Notification type (success, danger, warning, info)
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show`;
    notification.role = 'alert';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Add notification to container
    const container = document.querySelector('.container-fluid');
    container.insertBefore(notification, container.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 150);
    }, 5000);
}
