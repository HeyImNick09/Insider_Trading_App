/**
 * Signals Feed Component
 * 
 * Displays trading signals with confidence scores, directional indicators,
 * and action buttons for immediate trading
 */

import apiService from '../services/api.service.js';
import websocketService from '../services/websocket.service.js';
import Card from './Card.js';
import SignalBadge from './SignalBadge.js';

class SignalsFeed {
  /**
   * Create a new SignalsFeed component
   * @param {Object} options - Feed options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onSignalClick - Signal click callback (optional)
   * @param {Function} options.onActionClick - Action button click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onSignalClick = options.onSignalClick;
    this.onActionClick = options.onActionClick;
    
    this.signals = [];
    this.container = null;
    this.signalsCard = null;
    this.signalsList = null;
    
    this.isLoading = true;
    this.filters = {
      direction: 'all',
      minConfidence: 0,
      sectors: []
    };
  }

  /**
   * Initialize feed
   */
  async init() {
    this.container = document.getElementById(this.containerId);
    if (!this.container) {
      console.error(`Container element with ID "${this.containerId}" not found`);
      return;
    }
    
    // Render initial structure
    this.renderStructure();
    
    // Load data
    await this.loadSignals();
    
    // Set up WebSocket for real-time updates
    this.setupWebSocket();
  }

  /**
   * Render feed structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create signals card
    const signalsCardContainer = document.createElement('div');
    signalsCardContainer.id = 'signals-card-container';
    this.container.appendChild(signalsCardContainer);
    
    // Render components with loading state
    this.renderSignalsCard();
  }

  /**
   * Load signals data from API
   */
  async loadSignals() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/v1/signals/');
      this.signals = response.data || [];
      
      // Sort by confidence score (descending)
      this.signals.sort((a, b) => b.confidence_score - a.confidence_score);
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading signals:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Set up WebSocket for real-time signal updates
   */
  setupWebSocket() {
    websocketService.connect();
    
    // Subscribe to signals channel
    websocketService.subscribe('signals');
    
    // Listen for signal updates
    websocketService.addEventListener('signals', (data) => {
      if (data.action === 'new') {
        this.addSignal(data.signal);
      } else if (data.action === 'update') {
        this.updateSignal(data.signal);
      } else if (data.action === 'remove') {
        this.removeSignal(data.signalId);
      }
    });
  }

  /**
   * Add a new signal
   * @param {Object} newSignal - New signal data
   */
  addSignal(newSignal) {
    // Add to beginning of array
    this.signals.unshift(newSignal);
    
    // Sort by confidence score (descending)
    this.signals.sort((a, b) => b.confidence_score - a.confidence_score);
    
    // Limit to 100 signals
    if (this.signals.length > 100) {
      this.signals = this.signals.slice(0, 100);
    }
    
    this.updateComponents();
    
    // Show notification for high confidence signals
    if (newSignal.confidence_score >= 80) {
      this.showNotification(newSignal);
    }
  }

  /**
   * Update an existing signal
   * @param {Object} updatedSignal - Updated signal data
   */
  updateSignal(updatedSignal) {
    const index = this.signals.findIndex(s => s.id === updatedSignal.id);
    if (index !== -1) {
      this.signals[index] = updatedSignal;
      
      // Resort by confidence score (descending)
      this.signals.sort((a, b) => b.confidence_score - a.confidence_score);
      
      this.updateComponents();
    }
  }

  /**
   * Remove a signal
   * @param {string} signalId - Signal ID to remove
   */
  removeSignal(signalId) {
    this.signals = this.signals.filter(s => s.id !== signalId);
    this.updateComponents();
  }

  /**
   * Show notification for new high-confidence signal
   * @param {Object} signal - Signal data
   */
  showNotification(signal) {
    // Check if browser supports notifications
    if (!('Notification' in window)) return;
    
    // Check if permission is granted
    if (Notification.permission === 'granted') {
      this.createNotification(signal);
    } else if (Notification.permission !== 'denied') {
      // Request permission
      Notification.requestPermission().then(permission => {
        if (permission === 'granted') {
          this.createNotification(signal);
        }
      });
    }
  }

  /**
   * Create browser notification
   * @param {Object} signal - Signal data
   */
  createNotification(signal) {
    const title = `${signal.direction} Signal: ${signal.symbol}`;
    const options = {
      body: `${signal.company_name}\nConfidence: ${signal.confidence_score}%`,
      icon: '/favicon.ico'
    };
    
    const notification = new Notification(title, options);
    
    notification.onclick = () => {
      window.focus();
      if (this.onSignalClick) {
        this.onSignalClick(signal);
      }
    };
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateSignalsCard();
  }

  /**
   * Update loading state for all components
   */
  updateLoadingState() {
    if (this.signalsCard) {
      this.signalsCard.setLoading(this.isLoading);
    }
  }

  /**
   * Apply filters to signals
   * @returns {Array} - Filtered signals
   */
  getFilteredSignals() {
    return this.signals.filter(signal => {
      // Filter by direction
      if (this.filters.direction !== 'all' && signal.direction !== this.filters.direction) {
        return false;
      }
      
      // Filter by confidence
      if (signal.confidence_score < this.filters.minConfidence) {
        return false;
      }
      
      // Filter by sector
      if (this.filters.sectors.length > 0 && !this.filters.sectors.includes(signal.sector)) {
        return false;
      }
      
      return true;
    });
  }

  /**
   * Format relative time
   * @param {string} dateString - ISO date string
   * @returns {string} - Formatted relative time
   */
  formatRelativeTime(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffSec = Math.round(diffMs / 1000);
    const diffMin = Math.round(diffSec / 60);
    const diffHour = Math.round(diffMin / 60);
    const diffDay = Math.round(diffHour / 24);
    
    if (diffSec < 60) {
      return `${diffSec}s ago`;
    } else if (diffMin < 60) {
      return `${diffMin}m ago`;
    } else if (diffHour < 24) {
      return `${diffHour}h ago`;
    } else {
      return `${diffDay}d ago`;
    }
  }

  /**
   * Render signals card
   */
  renderSignalsCard() {
    const container = document.getElementById('signals-card-container');
    if (!container) return;
    
    // Create filter controls
    const filterControls = document.createElement('div');
    filterControls.className = 'mb-3';
    
    // Direction filter
    const directionFilter = document.createElement('div');
    directionFilter.className = 'btn-group btn-group-sm me-2';
    
    const allButton = document.createElement('button');
    allButton.className = `btn ${this.filters.direction === 'all' ? 'btn-primary' : 'btn-outline-primary'}`;
    allButton.textContent = 'All';
    allButton.addEventListener('click', () => {
      this.filters.direction = 'all';
      this.updateComponents();
    });
    
    const buyButton = document.createElement('button');
    buyButton.className = `btn ${this.filters.direction === 'BUY' ? 'btn-success' : 'btn-outline-success'}`;
    buyButton.textContent = 'Buy';
    buyButton.addEventListener('click', () => {
      this.filters.direction = 'BUY';
      this.updateComponents();
    });
    
    const sellButton = document.createElement('button');
    sellButton.className = `btn ${this.filters.direction === 'SELL' ? 'btn-danger' : 'btn-outline-danger'}`;
    sellButton.textContent = 'Sell';
    sellButton.addEventListener('click', () => {
      this.filters.direction = 'SELL';
      this.updateComponents();
    });
    
    const holdButton = document.createElement('button');
    holdButton.className = `btn ${this.filters.direction === 'HOLD' ? 'btn-warning' : 'btn-outline-warning'}`;
    holdButton.textContent = 'Hold';
    holdButton.addEventListener('click', () => {
      this.filters.direction = 'HOLD';
      this.updateComponents();
    });
    
    directionFilter.appendChild(allButton);
    directionFilter.appendChild(buyButton);
    directionFilter.appendChild(sellButton);
    directionFilter.appendChild(holdButton);
    
    filterControls.appendChild(directionFilter);
    
    // Confidence filter
    const confidenceFilter = document.createElement('div');
    confidenceFilter.className = 'form-inline d-inline-block';
    
    const confidenceLabel = document.createElement('label');
    confidenceLabel.className = 'me-2';
    confidenceLabel.textContent = 'Min Confidence:';
    
    const confidenceSelect = document.createElement('select');
    confidenceSelect.className = 'form-select form-select-sm';
    
    const options = [
      { value: 0, label: 'All' },
      { value: 50, label: '50%+' },
      { value: 70, label: '70%+' },
      { value: 90, label: '90%+' }
    ];
    
    options.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.minConfidence === option.value;
      confidenceSelect.appendChild(optionElement);
    });
    
    confidenceSelect.addEventListener('change', (e) => {
      this.filters.minConfidence = parseInt(e.target.value, 10);
      this.updateComponents();
    });
    
    confidenceFilter.appendChild(confidenceLabel);
    confidenceFilter.appendChild(confidenceSelect);
    
    filterControls.appendChild(confidenceFilter);
    
    // Create signals list
    const signalsList = document.createElement('div');
    signalsList.className = 'signals-list';
    this.signalsList = signalsList;
    
    // Get filtered signals
    const filteredSignals = this.getFilteredSignals();
    
    if (filteredSignals.length === 0) {
      const emptyState = document.createElement('div');
      emptyState.className = 'text-center py-4 text-muted';
      emptyState.textContent = this.isLoading ? 'Loading signals...' : 'No signals match the current filters';
      signalsList.appendChild(emptyState);
    } else {
      // Render each signal
      filteredSignals.forEach(signal => {
        const signalItem = this.renderSignalItem(signal);
        signalsList.appendChild(signalItem);
      });
    }
    
    // Create card content
    const content = document.createElement('div');
    content.appendChild(filterControls);
    content.appendChild(signalsList);
    
    // Create card
    this.signalsCard = new Card({
      title: 'Trading Signals',
      subtitle: `${filteredSignals.length} signals`,
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadSignals().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(this.signalsCard.render(content));
  }

  /**
   * Render individual signal item
   * @param {Object} signal - Signal data
   * @returns {HTMLElement} - Signal item element
   */
  renderSignalItem(signal) {
    const item = document.createElement('div');
    item.className = 'signal-item p-3 border-bottom';
    item.dataset.id = signal.id;
    
    if (this.onSignalClick) {
      item.classList.add('cursor-pointer');
      item.addEventListener('click', (e) => {
        // Don't trigger if clicking action buttons
        if (e.target.closest('.signal-actions')) return;
        this.onSignalClick(signal);
      });
    }
    
    // Header with symbol and direction
    const header = document.createElement('div');
    header.className = 'd-flex justify-content-between align-items-center mb-2';
    
    const symbolContainer = document.createElement('div');
    
    const symbol = document.createElement('span');
    symbol.className = 'h5 mb-0 me-2';
    symbol.textContent = signal.symbol;
    
    const companyName = document.createElement('span');
    companyName.className = 'text-muted small';
    companyName.textContent = signal.company_name;
    
    symbolContainer.appendChild(symbol);
    symbolContainer.appendChild(companyName);
    
    const directionBadge = new SignalBadge({
      direction: signal.direction,
      confidence: signal.confidence_score
    });
    
    header.appendChild(symbolContainer);
    header.appendChild(directionBadge.render());
    
    item.appendChild(header);
    
    // Signal details
    const details = document.createElement('div');
    details.className = 'signal-details mb-2 small';
    
    // Time horizon
    if (signal.time_horizon) {
      const timeHorizon = document.createElement('div');
      timeHorizon.innerHTML = `<strong>Time Horizon:</strong> ${signal.time_horizon}`;
      details.appendChild(timeHorizon);
    }
    
    // Price target (if available)
    if (signal.price_target) {
      const priceTarget = document.createElement('div');
      priceTarget.innerHTML = `<strong>Price Target:</strong> $${signal.price_target.toFixed(2)}`;
      details.appendChild(priceTarget);
    }
    
    // Sector and industry
    const sectorIndustry = document.createElement('div');
    sectorIndustry.innerHTML = `<strong>Sector:</strong> ${signal.sector} | <strong>Industry:</strong> ${signal.industry}`;
    details.appendChild(sectorIndustry);
    
    // Source and timestamp
    const sourceTime = document.createElement('div');
    sourceTime.className = 'text-muted mt-1';
    sourceTime.innerHTML = `<strong>Source:</strong> ${signal.source} | <strong>Created:</strong> ${this.formatRelativeTime(signal.created_at)}`;
    details.appendChild(sourceTime);
    
    item.appendChild(details);
    
    // Action buttons
    if (this.onActionClick) {
      const actions = document.createElement('div');
      actions.className = 'signal-actions mt-2';
      
      const actionButtons = document.createElement('div');
      actionButtons.className = 'btn-group btn-group-sm';
      
      const viewButton = document.createElement('button');
      viewButton.className = 'btn btn-outline-secondary';
      viewButton.innerHTML = '<i class="bi bi-eye"></i> View';
      viewButton.addEventListener('click', (e) => {
        e.stopPropagation();
        this.onActionClick('view', signal);
      });
      
      const tradeButton = document.createElement('button');
      tradeButton.className = 'btn btn-primary';
      tradeButton.innerHTML = '<i class="bi bi-lightning"></i> Trade';
      tradeButton.addEventListener('click', (e) => {
        e.stopPropagation();
        this.onActionClick('trade', signal);
      });
      
      const ignoreButton = document.createElement('button');
      ignoreButton.className = 'btn btn-outline-secondary';
      ignoreButton.innerHTML = '<i class="bi bi-x"></i>';
      ignoreButton.addEventListener('click', (e) => {
        e.stopPropagation();
        this.onActionClick('ignore', signal);
        
        // Remove from UI immediately for better UX
        item.style.opacity = '0.5';
        setTimeout(() => {
          if (item.parentNode) {
            item.parentNode.removeChild(item);
          }
        }, 300);
      });
      
      actionButtons.appendChild(viewButton);
      actionButtons.appendChild(tradeButton);
      actionButtons.appendChild(ignoreButton);
      
      actions.appendChild(actionButtons);
      item.appendChild(actions);
    }
    
    return item;
  }

  /**
   * Update signals card with current data
   */
  updateSignalsCard() {
    if (!this.signalsCard) return;
    
    const container = document.getElementById('signals-card-container');
    if (!container) return;
    
    this.renderSignalsCard();
  }
}

export default SignalsFeed;
