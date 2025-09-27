/**
 * Dashboard JavaScript for Insider Trading App - Alpaca Paper Trading Integration
 * Handles data fetching, chart rendering, and interactive functionality
 */

// Global variables
let performanceChart = null;
let apiKey = localStorage.getItem('api_key') || '';

// API endpoints
const API_BASE_URL = '/api/v1/paper-trading';
const ENDPOINTS = {
    STATUS: `${API_BASE_URL}/status`,
    ACCOUNT: `${API_BASE_URL}/account`,
    POSITIONS: `${API_BASE_URL}/positions`,
    ORDERS: `${API_BASE_URL}/orders`,
    PERFORMANCE: `${API_BASE_URL}/performance`,
    AUTO_TRADING_STATUS: `${API_BASE_URL}/auto-trading/status`,
    START_AUTO_TRADING: `${API_BASE_URL}/auto-trading/start`,
    STOP_AUTO_TRADING: `${API_BASE_URL}/auto-trading/stop`,
    RESET_CIRCUIT_BREAKER: `${API_BASE_URL}/auto-trading/reset-circuit-breaker`,
};

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Check if API key is set
    if (!apiKey) {
        promptForApiKey();
    }
    
    // Initialize dashboard
    initializeDashboard();
    
    // Set up event listeners
    setupEventListeners();
    
    // Refresh data every 60 seconds
    setInterval(refreshDashboardData, 60000);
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
 * Initialize dashboard with data
 */
async function initializeDashboard() {
    try {
        // Check connection status
        const statusResponse = await fetchData(ENDPOINTS.STATUS);
        updateConnectionStatus(statusResponse);
        
        // Fetch account data
        const accountData = await fetchData(ENDPOINTS.ACCOUNT);
        updateAccountInfo(accountData);
        
        // Fetch positions
        const positionsData = await fetchData(ENDPOINTS.POSITIONS);
        updatePositionsTable(positionsData);
        
        // Fetch orders
        const ordersData = await fetchData(ENDPOINTS.ORDERS);
        updateOrdersTable(ordersData);
        
        // Fetch performance data
        const performanceData = await fetchData(ENDPOINTS.PERFORMANCE, { period: '1M', timeframe: '1D' });
        updatePerformanceChart(performanceData);
        updatePerformanceMetrics(performanceData);
        
        // Fetch auto trading status
        const autoTradingStatus = await fetchData(ENDPOINTS.AUTO_TRADING_STATUS);
        updateAutoTradingStatus(autoTradingStatus);
        
        // Check market status
        checkMarketStatus();
        
    } catch (error) {
        console.error('Error initializing dashboard:', error);
        showNotification('Error loading dashboard data. Please check console for details.', 'danger');
    }
}

/**
 * Set up event listeners for interactive elements
 */
function setupEventListeners() {
    // Performance timeframe dropdown
    document.querySelectorAll('[data-timeframe]').forEach(item => {
        item.addEventListener('click', async (e) => {
            e.preventDefault();
            const timeframe = e.target.getAttribute('data-timeframe');
            document.getElementById('performanceTimeframe').textContent = timeframe;
            
            // Update performance chart
            const performanceData = await fetchData(ENDPOINTS.PERFORMANCE, { 
                period: timeframe, 
                timeframe: timeframe === '1D' ? '1Min' : '1D' 
            });
            updatePerformanceChart(performanceData);
            updatePerformanceMetrics(performanceData);
        });
    });
    
    // Auto trading buttons
    document.getElementById('start-auto-trading').addEventListener('click', async () => {
        try {
            await fetchData(ENDPOINTS.START_AUTO_TRADING, {}, 'POST');
            const autoTradingStatus = await fetchData(ENDPOINTS.AUTO_TRADING_STATUS);
            updateAutoTradingStatus(autoTradingStatus);
            showNotification('Auto trading started successfully', 'success');
        } catch (error) {
            console.error('Error starting auto trading:', error);
            showNotification('Error starting auto trading', 'danger');
        }
    });
    
    document.getElementById('stop-auto-trading').addEventListener('click', async () => {
        try {
            await fetchData(ENDPOINTS.STOP_AUTO_TRADING, {}, 'POST');
            const autoTradingStatus = await fetchData(ENDPOINTS.AUTO_TRADING_STATUS);
            updateAutoTradingStatus(autoTradingStatus);
            showNotification('Auto trading stopped successfully', 'success');
        } catch (error) {
            console.error('Error stopping auto trading:', error);
            showNotification('Error stopping auto trading', 'danger');
        }
    });
    
    document.getElementById('reset-circuit-breaker').addEventListener('click', async () => {
        try {
            await fetchData(ENDPOINTS.RESET_CIRCUIT_BREAKER, {}, 'POST');
            const autoTradingStatus = await fetchData(ENDPOINTS.AUTO_TRADING_STATUS);
            updateAutoTradingStatus(autoTradingStatus);
            showNotification('Circuit breaker reset successfully', 'success');
        } catch (error) {
            console.error('Error resetting circuit breaker:', error);
            showNotification('Error resetting circuit breaker', 'danger');
        }
    });
}

/**
 * Refresh all dashboard data
 */
async function refreshDashboardData() {
    try {
        // Fetch account data
        const accountData = await fetchData(ENDPOINTS.ACCOUNT);
        updateAccountInfo(accountData);
        
        // Fetch positions
        const positionsData = await fetchData(ENDPOINTS.POSITIONS);
        updatePositionsTable(positionsData);
        
        // Fetch orders
        const ordersData = await fetchData(ENDPOINTS.ORDERS);
        updateOrdersTable(ordersData);
        
        // Fetch auto trading status
        const autoTradingStatus = await fetchData(ENDPOINTS.AUTO_TRADING_STATUS);
        updateAutoTradingStatus(autoTradingStatus);
        
        // Check market status
        checkMarketStatus();
        
    } catch (error) {
        console.error('Error refreshing dashboard data:', error);
    }
}

/**
 * Fetch data from API
 * 
 * @param {string} endpoint - API endpoint
 * @param {Object} params - Query parameters
 * @param {string} method - HTTP method
 * @returns {Promise<Object>} - Response data
 */
async function fetchData(endpoint, params = {}, method = 'GET') {
    // Add query parameters
    const url = new URL(endpoint, window.location.origin);
    Object.keys(params).forEach(key => url.searchParams.append(key, params[key]));
    
    // Fetch options
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
            'X-API-Key': apiKey
        }
    };
    
    // Add body for POST requests
    if (method === 'POST' && Object.keys(params).length > 0) {
        options.body = JSON.stringify(params);
    }
    
    // Fetch data
    const response = await fetch(url, options);
    
    // Check for errors
    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'API request failed');
    }
    
    // Return data
    return await response.json();
}

/**
 * Update connection status
 * 
 * @param {Object} statusData - Status data
 */
function updateConnectionStatus(statusData) {
    const statusElement = document.getElementById('market-status');
    
    if (statusData.status === 'connected') {
        statusElement.innerHTML = '<i class="fas fa-circle text-success me-1"></i>Connected';
    } else {
        statusElement.innerHTML = '<i class="fas fa-circle text-danger me-1"></i>Disconnected';
    }
}

/**
 * Update account information
 * 
 * @param {Object} accountData - Account data
 */
function updateAccountInfo(accountData) {
    // Update portfolio value
    document.getElementById('portfolio-value').textContent = formatCurrency(accountData.portfolio_value);
    
    // Update cash balance
    document.getElementById('cash-balance').textContent = formatCurrency(accountData.cash);
    
    // Update daily P/L
    const dailyPL = accountData.equity_change_today;
    const dailyPLPercent = accountData.equity_change_pct * 100;
    const dailyPLElement = document.getElementById('daily-pl');
    
    dailyPLElement.textContent = `${formatCurrency(dailyPL)} (${dailyPLPercent.toFixed(2)}%)`;
    
    if (dailyPL > 0) {
        dailyPLElement.classList.add('positive');
        dailyPLElement.classList.remove('negative');
    } else if (dailyPL < 0) {
        dailyPLElement.classList.add('negative');
        dailyPLElement.classList.remove('positive');
    } else {
        dailyPLElement.classList.remove('positive', 'negative');
    }
}

/**
 * Update positions table
 * 
 * @param {Array} positionsData - Positions data
 */
function updatePositionsTable(positionsData) {
    const tableBody = document.querySelector('#positions-table tbody');
    tableBody.innerHTML = '';
    
    // Update open positions count
    document.getElementById('open-positions').textContent = positionsData.length;
    
    if (positionsData.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = '<td colspan="8" class="text-center">No open positions</td>';
        tableBody.appendChild(row);
        return;
    }
    
    // Add positions to table
    positionsData.forEach(position => {
        const row = document.createElement('tr');
        
        // Calculate P/L class
        const plClass = position.unrealized_pl > 0 ? 'positive' : position.unrealized_pl < 0 ? 'negative' : '';
        
        row.innerHTML = `
            <td>${position.symbol}</td>
            <td>${position.qty}</td>
            <td>${formatCurrency(position.avg_entry_price)}</td>
            <td>${formatCurrency(position.current_price)}</td>
            <td>${formatCurrency(position.market_value)}</td>
            <td class="${plClass}">${formatCurrency(position.unrealized_pl)}</td>
            <td class="${plClass}">${(position.unrealized_plpc * 100).toFixed(2)}%</td>
            <td>
                <button class="btn btn-sm btn-danger close-position" data-symbol="${position.symbol}">
                    Close
                </button>
            </td>
        `;
        
        tableBody.appendChild(row);
    });
    
    // Add event listeners to close position buttons
    document.querySelectorAll('.close-position').forEach(button => {
        button.addEventListener('click', async (e) => {
            const symbol = e.target.getAttribute('data-symbol');
            
            if (confirm(`Are you sure you want to close your position in ${symbol}?`)) {
                try {
                    await fetchData(`${API_BASE_URL}/positions/${symbol}`, {}, 'DELETE');
                    showNotification(`Position in ${symbol} closed successfully`, 'success');
                    
                    // Refresh positions
                    const positionsData = await fetchData(ENDPOINTS.POSITIONS);
                    updatePositionsTable(positionsData);
                    
                    // Refresh account data
                    const accountData = await fetchData(ENDPOINTS.ACCOUNT);
                    updateAccountInfo(accountData);
                } catch (error) {
                    console.error(`Error closing position in ${symbol}:`, error);
                    showNotification(`Error closing position in ${symbol}`, 'danger');
                }
            }
        });
    });
}

/**
 * Update orders table
 * 
 * @param {Array} ordersData - Orders data
 */
function updateOrdersTable(ordersData) {
    const tableBody = document.querySelector('#orders-table tbody');
    tableBody.innerHTML = '';
    
    if (ordersData.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = '<td colspan="6" class="text-center">No recent orders</td>';
        tableBody.appendChild(row);
        return;
    }
    
    // Add orders to table (limit to 10)
    ordersData.slice(0, 10).forEach(order => {
        const row = document.createElement('tr');
        
        // Format created time
        const createdDate = new Date(order.created_at);
        const formattedDate = createdDate.toLocaleString();
        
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
            <td>${formattedDate}</td>
        `;
        
        tableBody.appendChild(row);
    });
}

/**
 * Update performance chart
 * 
 * @param {Object} performanceData - Performance data
 */
function updatePerformanceChart(performanceData) {
    const ctx = document.getElementById('performanceChart').getContext('2d');
    
    // Destroy existing chart if it exists
    if (performanceChart) {
        performanceChart.destroy();
    }
    
    // Format timestamps
    const timestamps = performanceData.timestamps.map(ts => new Date(ts * 1000));
    
    // Create new chart
    performanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: timestamps,
            datasets: [{
                label: 'Portfolio Value',
                data: performanceData.equity,
                backgroundColor: 'rgba(78, 115, 223, 0.05)',
                borderColor: 'rgba(78, 115, 223, 1)',
                borderWidth: 2,
                pointRadius: 3,
                pointBackgroundColor: 'rgba(78, 115, 223, 1)',
                pointBorderColor: 'rgba(78, 115, 223, 1)',
                pointHoverRadius: 5,
                pointHoverBackgroundColor: 'rgba(78, 115, 223, 1)',
                pointHoverBorderColor: 'rgba(78, 115, 223, 1)',
                pointHitRadius: 10,
                pointBorderWidth: 2,
                lineTension: 0.3
            }]
        },
        options: {
            maintainAspectRatio: false,
            layout: {
                padding: {
                    left: 10,
                    right: 25,
                    top: 25,
                    bottom: 0
                }
            },
            scales: {
                x: {
                    type: 'time',
                    time: {
                        unit: 'day'
                    },
                    grid: {
                        display: false
                    },
                    ticks: {
                        maxTicksLimit: 7
                    }
                },
                y: {
                    ticks: {
                        maxTicksLimit: 5,
                        padding: 10,
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    },
                    grid: {
                        color: 'rgb(234, 236, 244)',
                        drawBorder: false,
                        borderDash: [2],
                        zeroLineBorderDash: [2]
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgb(255, 255, 255)',
                    bodyColor: '#858796',
                    titleMarginBottom: 10,
                    titleColor: '#6e707e',
                    titleFont: {
                        size: 14
                    },
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    intersect: false,
                    mode: 'index',
                    caretPadding: 10,
                    callbacks: {
                        label: function(context) {
                            return 'Portfolio Value: $' + context.raw.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

/**
 * Update performance metrics
 * 
 * @param {Object} performanceData - Performance data
 */
function updatePerformanceMetrics(performanceData) {
    // Update total return
    document.getElementById('total-return').textContent = `${performanceData.total_return.toFixed(2)}%`;
    
    // Update annualized return
    document.getElementById('annualized-return').textContent = `${performanceData.annualized_return.toFixed(2)}%`;
    
    // Update Sharpe ratio
    document.getElementById('sharpe-ratio').textContent = performanceData.sharpe_ratio.toFixed(2);
    
    // Update max drawdown
    document.getElementById('max-drawdown').textContent = `${performanceData.max_drawdown.toFixed(2)}%`;
    
    // Update win rate
    document.getElementById('win-rate').textContent = `${performanceData.win_rate.toFixed(2)}%`;
    
    // Update profit factor
    document.getElementById('profit-factor').textContent = performanceData.profit_factor.toFixed(2);
}

/**
 * Update auto trading status
 * 
 * @param {Object} statusData - Auto trading status data
 */
function updateAutoTradingStatus(statusData) {
    // Update status
    const statusElement = document.getElementById('auto-trading-status');
    statusElement.textContent = statusData.status;
    statusElement.className = statusData.running ? 'running' : 'stopped';
    
    // Update circuit breaker status
    const circuitBreakerElement = document.getElementById('circuit-breaker-status');
    circuitBreakerElement.textContent = statusData.circuit_breaker_triggered ? 'Triggered' : 'Not Triggered';
    circuitBreakerElement.className = statusData.circuit_breaker_triggered ? 'triggered' : '';
    
    // Update last check time
    document.getElementById('last-check-time').textContent = statusData.last_check_time ? new Date(statusData.last_check_time).toLocaleString() : 'N/A';
    
    // Update processed signals count
    document.getElementById('processed-signals-count').textContent = statusData.processed_signals_count;
    
    // Update max positions
    document.getElementById('max-positions').textContent = statusData.max_positions;
    
    // Update max position size
    document.getElementById('max-position-size').textContent = `${(statusData.max_position_size * 100).toFixed(2)}%`;
    
    // Update button states
    document.getElementById('start-auto-trading').disabled = statusData.running;
    document.getElementById('stop-auto-trading').disabled = !statusData.running;
    document.getElementById('reset-circuit-breaker').disabled = !statusData.circuit_breaker_triggered;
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
