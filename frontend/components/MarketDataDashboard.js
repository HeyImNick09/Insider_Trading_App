/**
 * Market Data Dashboard Component
 * 
 * Displays real-time market data with key technical indicators,
 * volume analysis, and correlation to insider activity
 */

import apiService from '../services/api.service.js';
import websocketService from '../services/websocket.service.js';
import Card from './Card.js';
import Chart from './Chart.js';
import DataTable from './DataTable.js';

class MarketDataDashboard {
  /**
   * Create a new MarketDataDashboard component
   * @param {Object} options - Dashboard options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onSymbolClick - Symbol click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onSymbolClick = options.onSymbolClick;
    
    this.marketData = [];
    this.selectedSymbol = null;
    this.container = null;
    this.symbolsTable = null;
    this.priceChart = null;
    this.indicatorsChart = null;
    this.volumeChart = null;
    this.insiderCorrelationChart = null;
    
    this.isLoading = true;
    this.timeframe = '1d';
    this.interval = '5m';
  }

  /**
   * Initialize dashboard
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
    await this.loadMarketData();
    
    // Set up WebSocket for real-time updates
    this.setupWebSocket();
  }

  /**
   * Render dashboard structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Symbols table (left)
    const symbolsTableContainer = document.createElement('div');
    symbolsTableContainer.className = 'col-span-4';
    symbolsTableContainer.id = 'market-symbols-container';
    dashboardGrid.appendChild(symbolsTableContainer);
    
    // Price chart (top right)
    const priceChartContainer = document.createElement('div');
    priceChartContainer.className = 'col-span-8';
    priceChartContainer.id = 'market-price-container';
    dashboardGrid.appendChild(priceChartContainer);
    
    // Technical indicators (middle right)
    const indicatorsContainer = document.createElement('div');
    indicatorsContainer.className = 'col-span-8';
    indicatorsContainer.id = 'market-indicators-container';
    dashboardGrid.appendChild(indicatorsContainer);
    
    // Volume analysis (bottom left)
    const volumeContainer = document.createElement('div');
    volumeContainer.className = 'col-span-6';
    volumeContainer.id = 'market-volume-container';
    dashboardGrid.appendChild(volumeContainer);
    
    // Insider correlation (bottom right)
    const correlationContainer = document.createElement('div');
    correlationContainer.className = 'col-span-6';
    correlationContainer.id = 'market-correlation-container';
    dashboardGrid.appendChild(correlationContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderSymbolsTable();
    this.renderPriceChart();
    this.renderIndicatorsChart();
    this.renderVolumeChart();
    this.renderInsiderCorrelationChart();
  }

  /**
   * Load market data from API
   */
  async loadMarketData() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/v1/market-data/');
      this.marketData = response.data || [];
      
      // Select first symbol by default if none selected
      if (!this.selectedSymbol && this.marketData.length > 0) {
        this.selectedSymbol = this.marketData[0].symbol;
      }
      
      this.isLoading = false;
      this.updateComponents();
      
      // Load historical data for selected symbol
      if (this.selectedSymbol) {
        await this.loadHistoricalData(this.selectedSymbol);
      }
    } catch (error) {
      console.error('Error loading market data:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Load historical data for a symbol
   * @param {string} symbol - Symbol to load data for
   */
  async loadHistoricalData(symbol) {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const params = {
        symbol,
        timeframe: this.timeframe,
        interval: this.interval
      };
      
      const response = await apiService.get('/api/v1/market-data/historical/', params);
      this.historicalData = response.data || {};
      
      // Load insider correlation data
      await this.loadInsiderCorrelation(symbol);
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading historical data:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Load insider correlation data for a symbol
   * @param {string} symbol - Symbol to load data for
   */
  async loadInsiderCorrelation(symbol) {
    try {
      const params = { symbol };
      
      const response = await apiService.get('/api/v1/market-data/insider-correlation/', params);
      this.correlationData = response.data || {};
      
      this.updateInsiderCorrelationChart();
    } catch (error) {
      console.error('Error loading insider correlation data:', error);
    }
  }

  /**
   * Set up WebSocket for real-time market data updates
   */
  setupWebSocket() {
    websocketService.connect();
    
    // Subscribe to market data channel
    websocketService.subscribe('market_data');
    
    // Listen for market data updates
    websocketService.addEventListener('market_data', (data) => {
      if (data.action === 'update') {
        this.updateMarketDataItem(data.symbol, data.data);
      }
    });
  }

  /**
   * Update a market data item
   * @param {string} symbol - Symbol to update
   * @param {Object} data - Updated data
   */
  updateMarketDataItem(symbol, data) {
    const index = this.marketData.findIndex(item => item.symbol === symbol);
    
    if (index !== -1) {
      this.marketData[index] = {
        ...this.marketData[index],
        ...data
      };
      
      // Update components if this is the selected symbol
      if (symbol === this.selectedSymbol) {
        this.updatePriceChart();
      }
      
      // Always update the symbols table
      this.updateSymbolsTable();
    }
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateSymbolsTable();
    this.updatePriceChart();
    this.updateIndicatorsChart();
    this.updateVolumeChart();
    this.updateInsiderCorrelationChart();
  }

  /**
   * Update loading state for all components
   */
  updateLoadingState() {
    // Components will be updated in their respective update methods
  }

  /**
   * Format currency value
   * @param {number} value - Value to format
   * @returns {string} - Formatted currency string
   */
  formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(value);
  }

  /**
   * Format percentage value
   * @param {number} value - Value to format
   * @returns {string} - Formatted percentage string
   */
  formatPercentage(value) {
    return new Intl.NumberFormat('en-US', {
      style: 'percent',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(value / 100);
  }

  /**
   * Format large number with abbreviations
   * @param {number} value - Value to format
   * @returns {string} - Formatted number string
   */
  formatLargeNumber(value) {
    if (value >= 1000000000) {
      return `${(value / 1000000000).toFixed(2)}B`;
    } else if (value >= 1000000) {
      return `${(value / 1000000).toFixed(2)}M`;
    } else if (value >= 1000) {
      return `${(value / 1000).toFixed(2)}K`;
    }
    return value.toString();
  }

  /**
   * Get value CSS class based on sign
   * @param {number} value - Value to check
   * @returns {string} - CSS class name
   */
  getValueClass(value) {
    if (value > 0) return 'value-positive';
    if (value < 0) return 'value-negative';
    return 'value-neutral';
  }

  /**
   * Render symbols table
   */
  renderSymbolsTable() {
    const container = document.getElementById('market-symbols-container');
    if (!container) return;
    
    // Define columns
    const columns = [
      {
        key: 'symbol',
        label: 'Symbol',
        sortable: true
      },
      {
        key: 'price',
        label: 'Price',
        sortable: true,
        formatter: (value) => this.formatCurrency(value)
      },
      {
        key: 'change_percent',
        label: 'Change',
        sortable: true,
        formatter: (value) => {
          const className = this.getValueClass(value);
          const sign = value > 0 ? '+' : '';
          return `<span class="${className}">${sign}${this.formatPercentage(value)}</span>`;
        }
      },
      {
        key: 'volume',
        label: 'Volume',
        sortable: true,
        formatter: (value) => this.formatLargeNumber(value)
      }
    ];
    
    // Create card with table
    const card = new Card({
      title: 'Market Data',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadMarketData().then(callback);
      }
    });
    
    // Create table
    this.symbolsTable = new DataTable({
      columns,
      data: this.marketData,
      sortable: true,
      filterable: true,
      pageable: true,
      pageSize: 20,
      onRowClick: (row) => {
        this.selectedSymbol = row.symbol;
        this.loadHistoricalData(row.symbol);
        
        if (this.onSymbolClick) {
          this.onSymbolClick(row.symbol);
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(this.symbolsTable.render()));
    
    // Highlight selected symbol
    if (this.selectedSymbol) {
      const rows = container.querySelectorAll('tbody tr');
      rows.forEach(row => {
        const cells = row.querySelectorAll('td');
        if (cells.length > 0 && cells[0].textContent === this.selectedSymbol) {
          row.classList.add('table-active');
        }
      });
    }
  }

  /**
   * Update symbols table with current data
   */
  updateSymbolsTable() {
    if (!this.symbolsTable) return;
    
    const container = document.getElementById('market-symbols-container');
    if (!container) return;
    
    this.renderSymbolsTable();
  }

  /**
   * Render price chart
   */
  renderPriceChart() {
    const container = document.getElementById('market-price-container');
    if (!container) return;
    
    // Create timeframe selector
    const timeframeSelector = document.createElement('div');
    timeframeSelector.className = 'btn-group btn-group-sm mb-3';
    
    const timeframes = [
      { value: '1d', label: '1D' },
      { value: '5d', label: '5D' },
      { value: '1m', label: '1M' },
      { value: '3m', label: '3M' },
      { value: '6m', label: '6M' },
      { value: '1y', label: '1Y' },
      { value: '5y', label: '5Y' }
    ];
    
    timeframes.forEach(tf => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `btn ${this.timeframe === tf.value ? 'btn-primary' : 'btn-outline-primary'}`;
      button.textContent = tf.label;
      button.addEventListener('click', () => {
        this.timeframe = tf.value;
        
        // Adjust interval based on timeframe
        if (tf.value === '1d') {
          this.interval = '5m';
        } else if (['5d', '1m'].includes(tf.value)) {
          this.interval = '1h';
        } else if (['3m', '6m'].includes(tf.value)) {
          this.interval = '1d';
        } else {
          this.interval = '1wk';
        }
        
        if (this.selectedSymbol) {
          this.loadHistoricalData(this.selectedSymbol);
        }
      });
      
      timeframeSelector.appendChild(button);
    });
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '400px';
    
    // Create content with timeframe selector and chart
    const content = document.createElement('div');
    content.appendChild(timeframeSelector);
    content.appendChild(chartContainer);
    
    // Get selected symbol data
    const symbolData = this.marketData.find(item => item.symbol === this.selectedSymbol);
    
    // Create card with chart
    const card = new Card({
      title: symbolData ? `${symbolData.symbol} Price Chart` : 'Price Chart',
      subtitle: symbolData ? symbolData.company_name : '',
      loading: this.isLoading,
      onRefresh: (callback) => {
        if (this.selectedSymbol) {
          this.loadHistoricalData(this.selectedSymbol).then(callback);
        } else {
          callback();
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
    
    // Create chart if we have historical data
    if (this.historicalData && this.historicalData.prices) {
      const prices = this.historicalData.prices;
      
      // Prepare chart data
      const chartData = {
        labels: prices.map(p => new Date(p.timestamp).toLocaleString()),
        datasets: [
          {
            label: this.selectedSymbol,
            data: prices.map(p => p.close),
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.1
          }
        ]
      };
      
      // Create chart
      this.priceChart = new Chart({
        type: 'line',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: {
            mode: 'index',
            intersect: false
          },
          scales: {
            x: {
              ticks: {
                maxTicksLimit: 10
              }
            },
            y: {
              ticks: {
                callback: (value) => this.formatCurrency(value)
              }
            }
          },
          plugins: {
            tooltip: {
              callbacks: {
                label: (context) => {
                  const value = context.raw;
                  return `${context.dataset.label}: ${this.formatCurrency(value)}`;
                }
              }
            }
          }
        }
      });
      
      chartContainer.appendChild(this.priceChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Select a symbol to view price chart';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update price chart with current data
   */
  updatePriceChart() {
    if (!this.priceChart && !this.selectedSymbol) return;
    
    const container = document.getElementById('market-price-container');
    if (!container) return;
    
    this.renderPriceChart();
  }

  /**
   * Render technical indicators chart
   */
  renderIndicatorsChart() {
    const container = document.getElementById('market-indicators-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Technical Indicators',
      loading: this.isLoading,
      onRefresh: (callback) => {
        if (this.selectedSymbol) {
          this.loadHistoricalData(this.selectedSymbol).then(callback);
        } else {
          callback();
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have historical data
    if (this.historicalData && this.historicalData.indicators) {
      const indicators = this.historicalData.indicators;
      
      // Prepare chart data
      const chartData = {
        labels: indicators.map(i => new Date(i.timestamp).toLocaleString()),
        datasets: [
          {
            label: 'RSI (14)',
            data: indicators.map(i => i.rsi_14),
            borderColor: 'rgb(239, 68, 68)',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            borderWidth: 2,
            yAxisID: 'y-rsi'
          },
          {
            label: 'MACD',
            data: indicators.map(i => i.macd),
            borderColor: 'rgb(16, 185, 129)',
            backgroundColor: 'rgba(16, 185, 129, 0.1)',
            borderWidth: 2,
            yAxisID: 'y-macd'
          },
          {
            label: 'MACD Signal',
            data: indicators.map(i => i.macd_signal),
            borderColor: 'rgb(245, 158, 11)',
            backgroundColor: 'rgba(245, 158, 11, 0.1)',
            borderWidth: 2,
            yAxisID: 'y-macd'
          }
        ]
      };
      
      // Create chart
      this.indicatorsChart = new Chart({
        type: 'line',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: {
            mode: 'index',
            intersect: false
          },
          scales: {
            x: {
              ticks: {
                maxTicksLimit: 10
              }
            },
            'y-rsi': {
              type: 'linear',
              display: true,
              position: 'left',
              min: 0,
              max: 100,
              title: {
                display: true,
                text: 'RSI'
              },
              grid: {
                drawOnChartArea: false
              }
            },
            'y-macd': {
              type: 'linear',
              display: true,
              position: 'right',
              title: {
                display: true,
                text: 'MACD'
              },
              grid: {
                drawOnChartArea: false
              }
            }
          }
        }
      });
      
      chartContainer.appendChild(this.indicatorsChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Select a symbol to view technical indicators';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update technical indicators chart with current data
   */
  updateIndicatorsChart() {
    if (!this.indicatorsChart && !this.selectedSymbol) return;
    
    const container = document.getElementById('market-indicators-container');
    if (!container) return;
    
    this.renderIndicatorsChart();
  }

  /**
   * Render volume chart
   */
  renderVolumeChart() {
    const container = document.getElementById('market-volume-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Volume Analysis',
      loading: this.isLoading,
      onRefresh: (callback) => {
        if (this.selectedSymbol) {
          this.loadHistoricalData(this.selectedSymbol).then(callback);
        } else {
          callback();
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have historical data
    if (this.historicalData && this.historicalData.prices) {
      const prices = this.historicalData.prices;
      
      // Prepare chart data
      const chartData = {
        labels: prices.map(p => new Date(p.timestamp).toLocaleString()),
        datasets: [
          {
            label: 'Volume',
            data: prices.map(p => p.volume),
            backgroundColor: prices.map(p => p.close > p.open ? 'rgba(16, 185, 129, 0.6)' : 'rgba(239, 68, 68, 0.6)'),
            borderColor: prices.map(p => p.close > p.open ? 'rgb(16, 185, 129)' : 'rgb(239, 68, 68)'),
            borderWidth: 1,
            type: 'bar'
          },
          {
            label: 'Average Volume',
            data: prices.map(p => p.avg_volume),
            borderColor: 'rgb(107, 114, 128)',
            borderWidth: 2,
            borderDash: [5, 5],
            type: 'line',
            fill: false
          }
        ]
      };
      
      // Create chart
      this.volumeChart = new Chart({
        type: 'bar',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: {
              ticks: {
                maxTicksLimit: 10
              }
            },
            y: {
              ticks: {
                callback: (value) => this.formatLargeNumber(value)
              }
            }
          },
          plugins: {
            tooltip: {
              callbacks: {
                label: (context) => {
                  const value = context.raw;
                  return `${context.dataset.label}: ${this.formatLargeNumber(value)}`;
                }
              }
            }
          }
        }
      });
      
      chartContainer.appendChild(this.volumeChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Select a symbol to view volume analysis';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update volume chart with current data
   */
  updateVolumeChart() {
    if (!this.volumeChart && !this.selectedSymbol) return;
    
    const container = document.getElementById('market-volume-container');
    if (!container) return;
    
    this.renderVolumeChart();
  }

  /**
   * Render insider correlation chart
   */
  renderInsiderCorrelationChart() {
    const container = document.getElementById('market-correlation-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Insider Activity Correlation',
      loading: this.isLoading,
      onRefresh: (callback) => {
        if (this.selectedSymbol) {
          this.loadInsiderCorrelation(this.selectedSymbol).then(callback);
        } else {
          callback();
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have correlation data
    if (this.correlationData && this.correlationData.dates) {
      const correlation = this.correlationData;
      
      // Prepare chart data
      const chartData = {
        labels: correlation.dates.map(d => new Date(d).toLocaleDateString()),
        datasets: [
          {
            label: 'Price',
            data: correlation.prices,
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            borderWidth: 2,
            yAxisID: 'y-price',
            fill: false
          },
          {
            label: 'Insider Transactions',
            data: correlation.transactions,
            borderColor: 'rgb(139, 92, 246)',
            backgroundColor: 'rgba(139, 92, 246, 0.6)',
            borderWidth: 0,
            type: 'bar',
            yAxisID: 'y-transactions'
          }
        ]
      };
      
      // Create chart
      this.insiderCorrelationChart = new Chart({
        type: 'line',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: {
              ticks: {
                maxTicksLimit: 10
              }
            },
            'y-price': {
              type: 'linear',
              display: true,
              position: 'left',
              title: {
                display: true,
                text: 'Price'
              },
              ticks: {
                callback: (value) => this.formatCurrency(value)
              }
            },
            'y-transactions': {
              type: 'linear',
              display: true,
              position: 'right',
              title: {
                display: true,
                text: 'Transactions'
              },
              grid: {
                drawOnChartArea: false
              }
            }
          }
        }
      });
      
      chartContainer.appendChild(this.insiderCorrelationChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Select a symbol to view insider correlation';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update insider correlation chart with current data
   */
  updateInsiderCorrelationChart() {
    if (!this.insiderCorrelationChart && !this.selectedSymbol) return;
    
    const container = document.getElementById('market-correlation-container');
    if (!container) return;
    
    this.renderInsiderCorrelationChart();
  }
}

export default MarketDataDashboard;
