/**
 * Settings JavaScript for Insider Trading App - Alpaca Paper Trading Integration
 * Handles saving and loading trading parameters
 */

// API endpoints
const API_BASE_URL = '/api/v1/paper-trading';
const ENDPOINTS = {
    STATUS: `${API_BASE_URL}/status`,
    SETTINGS: `${API_BASE_URL}/settings`,
};

// Default settings
const DEFAULT_SETTINGS = {
    // API settings
    apiKey: '',
    apiSecret: '',
    paperTrading: true,
    
    // Position sizing
    maxPositionSize: 0.1,
    maxPositions: 10,
    
    // Risk management
    stopLossPercent: 0.05,
    takeProfitPercent: 0.15,
    circuitBreakerDailyLoss: 0.03,
    circuitBreakerMaxDrawdown: 0.15,
    
    // Signal evaluation
    minConfidence: 0.7,
    minSignalAge: 5,
    maxSignalAge: 24,
    maxSectorExposure: 0.25,
    
    // Preferred signal types
    preferredSignalTypes: ['Insider Buy', 'Earnings Beat', 'Analyst Upgrade']
};

// Initialize settings when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Load settings
    loadSettings();
    
    // Set up event listeners
    setupEventListeners();
    
    // Check API connection
    checkApiConnection();
});

/**
 * Load settings from local storage
 */
function loadSettings() {
    // Get settings from local storage
    const storedSettings = localStorage.getItem('trading_settings');
    let settings = DEFAULT_SETTINGS;
    
    if (storedSettings) {
        try {
            settings = JSON.parse(storedSettings);
        } catch (error) {
            console.error('Error parsing stored settings:', error);
        }
    }
    
    // Fill form with settings
    document.getElementById('api-key').value = settings.apiKey || '';
    document.getElementById('api-secret').value = settings.apiSecret || '';
    document.getElementById('paper-trading').checked = settings.paperTrading !== false;
    
    document.getElementById('max-position-size').value = settings.maxPositionSize || DEFAULT_SETTINGS.maxPositionSize;
    document.getElementById('max-positions').value = settings.maxPositions || DEFAULT_SETTINGS.maxPositions;
    
    document.getElementById('stop-loss-percent').value = settings.stopLossPercent || DEFAULT_SETTINGS.stopLossPercent;
    document.getElementById('take-profit-percent').value = settings.takeProfitPercent || DEFAULT_SETTINGS.takeProfitPercent;
    document.getElementById('circuit-breaker-daily-loss').value = settings.circuitBreakerDailyLoss || DEFAULT_SETTINGS.circuitBreakerDailyLoss;
    document.getElementById('circuit-breaker-max-drawdown').value = settings.circuitBreakerMaxDrawdown || DEFAULT_SETTINGS.circuitBreakerMaxDrawdown;
    
    document.getElementById('min-confidence').value = settings.minConfidence || DEFAULT_SETTINGS.minConfidence;
    document.getElementById('min-signal-age').value = settings.minSignalAge || DEFAULT_SETTINGS.minSignalAge;
    document.getElementById('max-signal-age').value = settings.maxSignalAge || DEFAULT_SETTINGS.maxSignalAge;
    document.getElementById('max-sector-exposure').value = settings.maxSectorExposure || DEFAULT_SETTINGS.maxSectorExposure;
    
    // Set preferred signal types
    const preferredSignalTypes = settings.preferredSignalTypes || DEFAULT_SETTINGS.preferredSignalTypes;
    document.getElementById('signal-insider-buy').checked = preferredSignalTypes.includes('Insider Buy');
    document.getElementById('signal-earnings-beat').checked = preferredSignalTypes.includes('Earnings Beat');
    document.getElementById('signal-analyst-upgrade').checked = preferredSignalTypes.includes('Analyst Upgrade');
    document.getElementById('signal-price-target-increase').checked = preferredSignalTypes.includes('Price Target Increase');
    document.getElementById('signal-institutional-buying').checked = preferredSignalTypes.includes('Institutional Buying');
}

/**
 * Save settings to local storage
 */
function saveSettings() {
    // Get values from form
    const settings = {
        // API settings
        apiKey: document.getElementById('api-key').value,
        apiSecret: document.getElementById('api-secret').value,
        paperTrading: document.getElementById('paper-trading').checked,
        
        // Position sizing
        maxPositionSize: parseFloat(document.getElementById('max-position-size').value),
        maxPositions: parseInt(document.getElementById('max-positions').value),
        
        // Risk management
        stopLossPercent: parseFloat(document.getElementById('stop-loss-percent').value),
        takeProfitPercent: parseFloat(document.getElementById('take-profit-percent').value),
        circuitBreakerDailyLoss: parseFloat(document.getElementById('circuit-breaker-daily-loss').value),
        circuitBreakerMaxDrawdown: parseFloat(document.getElementById('circuit-breaker-max-drawdown').value),
        
        // Signal evaluation
        minConfidence: parseFloat(document.getElementById('min-confidence').value),
        minSignalAge: parseInt(document.getElementById('min-signal-age').value),
        maxSignalAge: parseInt(document.getElementById('max-signal-age').value),
        maxSectorExposure: parseFloat(document.getElementById('max-sector-exposure').value),
        
        // Preferred signal types
        preferredSignalTypes: getPreferredSignalTypes()
    };
    
    // Save to local storage
    localStorage.setItem('trading_settings', JSON.stringify(settings));
    
    // Save API key for other pages
    localStorage.setItem('api_key', settings.apiKey);
    
    // Show success message
    showNotification('Settings saved successfully', 'success');
}

/**
 * Get preferred signal types from checkboxes
 * 
 * @returns {Array} - Array of preferred signal types
 */
function getPreferredSignalTypes() {
    const preferredSignalTypes = [];
    
    if (document.getElementById('signal-insider-buy').checked) {
        preferredSignalTypes.push('Insider Buy');
    }
    
    if (document.getElementById('signal-earnings-beat').checked) {
        preferredSignalTypes.push('Earnings Beat');
    }
    
    if (document.getElementById('signal-analyst-upgrade').checked) {
        preferredSignalTypes.push('Analyst Upgrade');
    }
    
    if (document.getElementById('signal-price-target-increase').checked) {
        preferredSignalTypes.push('Price Target Increase');
    }
    
    if (document.getElementById('signal-institutional-buying').checked) {
        preferredSignalTypes.push('Institutional Buying');
    }
    
    return preferredSignalTypes;
}

/**
 * Reset settings to defaults
 */
function resetSettings() {
    // Confirm reset
    if (!confirm('Are you sure you want to reset all settings to defaults?')) {
        return;
    }
    
    // Remove from local storage
    localStorage.removeItem('trading_settings');
    
    // Load default settings
    loadSettings();
    
    // Show success message
    showNotification('Settings reset to defaults', 'success');
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Form submission
    document.getElementById('settings-form').addEventListener('submit', function(e) {
        e.preventDefault();
        saveSettings();
    });
    
    // Reset to defaults
    document.getElementById('reset-defaults').addEventListener('click', resetSettings);
    
    // Toggle API key visibility
    document.getElementById('toggle-api-key').addEventListener('click', function() {
        const apiKeyInput = document.getElementById('api-key');
        const icon = this.querySelector('i');
        
        if (apiKeyInput.type === 'password') {
            apiKeyInput.type = 'text';
            icon.classList.remove('fa-eye');
            icon.classList.add('fa-eye-slash');
        } else {
            apiKeyInput.type = 'password';
            icon.classList.remove('fa-eye-slash');
            icon.classList.add('fa-eye');
        }
    });
    
    // Toggle API secret visibility
    document.getElementById('toggle-api-secret').addEventListener('click', function() {
        const apiSecretInput = document.getElementById('api-secret');
        const icon = this.querySelector('i');
        
        if (apiSecretInput.type === 'password') {
            apiSecretInput.type = 'text';
            icon.classList.remove('fa-eye');
            icon.classList.add('fa-eye-slash');
        } else {
            apiSecretInput.type = 'password';
            icon.classList.remove('fa-eye-slash');
            icon.classList.add('fa-eye');
        }
    });
    
    // Test API connection
    document.getElementById('test-connection').addEventListener('click', checkApiConnection);
}

/**
 * Check API connection
 */
async function checkApiConnection() {
    const apiStatusIndicator = document.getElementById('api-status-indicator');
    const apiStatusText = document.getElementById('api-status-text');
    
    // Get API key from form
    const apiKey = document.getElementById('api-key').value;
    
    if (!apiKey) {
        apiStatusIndicator.className = 'status-indicator status-inactive';
        apiStatusText.textContent = 'API key not provided';
        apiStatusText.className = 'text-danger';
        return;
    }
    
    try {
        // Show loading state
        apiStatusIndicator.className = 'status-indicator status-pending';
        apiStatusText.textContent = 'Testing connection...';
        apiStatusText.className = '';
        
        // Fetch status
        const response = await fetch(ENDPOINTS.STATUS, {
            headers: {
                'X-API-Key': apiKey
            }
        });
        
        if (!response.ok) {
            throw new Error('API request failed');
        }
        
        const data = await response.json();
        
        // Update status
        if (data.status === 'connected') {
            apiStatusIndicator.className = 'status-indicator status-active';
            apiStatusText.textContent = `Connected to Alpaca ${document.getElementById('paper-trading').checked ? 'Paper Trading' : 'Live Trading'} API`;
            apiStatusText.className = 'text-success';
        } else {
            apiStatusIndicator.className = 'status-indicator status-inactive';
            apiStatusText.textContent = 'Failed to connect to Alpaca API';
            apiStatusText.className = 'text-danger';
        }
    } catch (error) {
        console.error('Error checking API connection:', error);
        
        // Update status
        apiStatusIndicator.className = 'status-indicator status-inactive';
        apiStatusText.textContent = 'Failed to connect to Alpaca API';
        apiStatusText.className = 'text-danger';
    }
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
