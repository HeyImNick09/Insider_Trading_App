/**
 * Positions Dashboard Component
 * 
 * Displays current portfolio positions with real-time P&L tracking,
 * allocation pie chart, and risk exposure metrics
 */

import apiService from '../services/api.service.js';
import websocketService from '../services/websocket.service.js';
import Card from './Card.js';
import DataTable from './DataTable.js';
import Chart from './Chart.js';

class PositionsDashboard {
  /**
   * Create a new PositionsDashboard component
   * @param {Object} options - Dashboard options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onPositionClick - Position click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onPositionClick = options.onPositionClick;
    
    this.positions = [];
    this.container = null;
    this.positionsTable = null;
    this.allocationChart = null;
    this.riskExposureChart = null;
    this.summaryCard = null;
    
    this.isLoading = true;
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
    await this.loadPositions();
    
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
    
    // Summary card (top left)
    const summaryCardContainer = document.createElement('div');
    summaryCardContainer.className = 'col-span-4';
    summaryCardContainer.id = 'positions-summary-container';
    dashboardGrid.appendChild(summaryCardContainer);
    
    // Allocation chart (top right)
    const allocationChartContainer = document.createElement('div');
    allocationChartContainer.className = 'col-span-8';
    allocationChartContainer.id = 'positions-allocation-container';
    dashboardGrid.appendChild(allocationChartContainer);
    
    // Positions table (bottom)
    const positionsTableContainer = document.createElement('div');
    positionsTableContainer.className = 'col-span-12';
    positionsTableContainer.id = 'positions-table-container';
    dashboardGrid.appendChild(positionsTableContainer);
    
    // Risk exposure (bottom)
    const riskExposureContainer = document.createElement('div');
    riskExposureContainer.className = 'col-span-12';
    riskExposureContainer.id = 'positions-risk-container';
    dashboardGrid.appendChild(riskExposureContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderSummaryCard();
    this.renderAllocationChart();
    this.renderPositionsTable();
    this.renderRiskExposureChart();
  }

  /**
   * Load positions data from API
   */
  async loadPositions() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/v1/positions/');
      this.positions = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading positions:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Set up WebSocket for real-time position updates
   */
  setupWebSocket() {
    websocketService.connect();
    
    // Subscribe to positions channel
    websocketService.subscribe('positions');
    
    // Listen for position updates
    websocketService.addEventListener('positions', (data) => {
      if (data.action === 'update') {
        this.updatePosition(data.position);
      } else if (data.action === 'add') {
        this.addPosition(data.position);
      } else if (data.action === 'remove') {
        this.removePosition(data.positionId);
      }
    });
  }

  /**
   * Update a single position
   * @param {Object} updatedPosition - Updated position data
   */
  updatePosition(updatedPosition) {
    const index = this.positions.findIndex(p => p.id === updatedPosition.id);
    if (index !== -1) {
      this.positions[index] = updatedPosition;
      this.updateComponents();
    }
  }

  /**
   * Add a new position
   * @param {Object} newPosition - New position data
   */
  addPosition(newPosition) {
    this.positions.push(newPosition);
    this.updateComponents();
  }

  /**
   * Remove a position
   * @param {string} positionId - Position ID to remove
   */
  removePosition(positionId) {
    this.positions = this.positions.filter(p => p.id !== positionId);
    this.updateComponents();
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateSummaryCard();
    this.updateAllocationChart();
    this.updatePositionsTable();
    this.updateRiskExposureChart();
  }

  /**
   * Update loading state for all components
   */
  updateLoadingState() {
    if (this.summaryCard) {
      this.summaryCard.setLoading(this.isLoading);
    }
    
    // Other components will be updated in their respective update methods
  }

  /**
   * Calculate portfolio summary metrics
   * @returns {Object} - Summary metrics
   */
  calculateSummary() {
    const summary = {
      totalValue: 0,
      totalCost: 0,
      unrealizedPL: 0,
      unrealizedPLPercent: 0,
      realizedPL: 0,
      positionsCount: this.positions.length,
      riskScore: 0
    };
    
    if (this.positions.length === 0) {
      return summary;
    }
    
    // Calculate totals
    this.positions.forEach(position => {
      summary.totalValue += position.market_value;
      summary.totalCost += position.cost_basis;
      summary.unrealizedPL += position.unrealized_pl;
      summary.realizedPL += position.realized_pl;
    });
    
    // Calculate percentages
    if (summary.totalCost > 0) {
      summary.unrealizedPLPercent = (summary.unrealizedPL / summary.totalCost) * 100;
    }
    
    // Calculate average risk score (weighted by market value)
    let totalRiskWeight = 0;
    this.positions.forEach(position => {
      summary.riskScore += position.risk_score * position.market_value;
      totalRiskWeight += position.market_value;
    });
    
    if (totalRiskWeight > 0) {
      summary.riskScore = summary.riskScore / totalRiskWeight;
    }
    
    return summary;
  }

  /**
   * Format currency value
   * @param {number} value - Value to format
   * @returns {string} - Formatted currency string
   */
  formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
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
   * Render summary card
   */
  renderSummaryCard() {
    const container = document.getElementById('positions-summary-container');
    if (!container) return;
    
    const summary = this.calculateSummary();
    
    const content = document.createElement('div');
    content.className = 'summary-content';
    
    // Total value
    const totalValueDiv = document.createElement('div');
    totalValueDiv.className = 'mb-3';
    
    const totalValueLabel = document.createElement('div');
    totalValueLabel.className = 'text-secondary mb-1';
    totalValueLabel.textContent = 'Portfolio Value';
    
    const totalValueAmount = document.createElement('div');
    totalValueAmount.className = 'h3';
    totalValueAmount.textContent = this.formatCurrency(summary.totalValue);
    
    totalValueDiv.appendChild(totalValueLabel);
    totalValueDiv.appendChild(totalValueAmount);
    content.appendChild(totalValueDiv);
    
    // Unrealized P&L
    const unrealizedDiv = document.createElement('div');
    unrealizedDiv.className = 'mb-3';
    
    const unrealizedLabel = document.createElement('div');
    unrealizedLabel.className = 'text-secondary mb-1';
    unrealizedLabel.textContent = 'Unrealized P&L';
    
    const unrealizedAmount = document.createElement('div');
    unrealizedAmount.className = `h4 ${this.getValueClass(summary.unrealizedPL)}`;
    unrealizedAmount.textContent = `${this.formatCurrency(summary.unrealizedPL)} (${this.formatPercentage(summary.unrealizedPLPercent)})`;
    
    unrealizedDiv.appendChild(unrealizedLabel);
    unrealizedDiv.appendChild(unrealizedAmount);
    content.appendChild(unrealizedDiv);
    
    // Positions count
    const positionsDiv = document.createElement('div');
    positionsDiv.className = 'mb-3';
    
    const positionsLabel = document.createElement('div');
    positionsLabel.className = 'text-secondary mb-1';
    positionsLabel.textContent = 'Open Positions';
    
    const positionsCount = document.createElement('div');
    positionsCount.className = 'h5';
    positionsCount.textContent = summary.positionsCount;
    
    positionsDiv.appendChild(positionsLabel);
    positionsDiv.appendChild(positionsCount);
    content.appendChild(positionsDiv);
    
    // Risk score
    const riskDiv = document.createElement('div');
    
    const riskLabel = document.createElement('div');
    riskLabel.className = 'text-secondary mb-1';
    riskLabel.textContent = 'Portfolio Risk Score';
    
    const riskScore = document.createElement('div');
    riskScore.className = 'h5';
    riskScore.textContent = summary.riskScore.toFixed(2);
    
    riskDiv.appendChild(riskLabel);
    riskDiv.appendChild(riskScore);
    content.appendChild(riskDiv);
    
    // Create card
    this.summaryCard = new Card({
      title: 'Portfolio Summary',
      className: 'h-100',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPositions().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(this.summaryCard.render(content));
  }

  /**
   * Update summary card with current data
   */
  updateSummaryCard() {
    if (!this.summaryCard) return;
    
    const container = document.getElementById('positions-summary-container');
    if (!container) return;
    
    this.renderSummaryCard();
  }

  /**
   * Render allocation chart
   */
  renderAllocationChart() {
    const container = document.getElementById('positions-allocation-container');
    if (!container) return;
    
    // Prepare data for pie chart
    const chartData = {
      labels: [],
      datasets: [{
        data: [],
        backgroundColor: [
          '#3b82f6', // blue
          '#10b981', // green
          '#f59e0b', // yellow
          '#ef4444', // red
          '#8b5cf6', // purple
          '#ec4899', // pink
          '#6366f1', // indigo
          '#14b8a6', // teal
          '#f97316', // orange
          '#84cc16'  // lime
        ],
        borderWidth: 1
      }]
    };
    
    // Group by sector
    const sectorData = {};
    this.positions.forEach(position => {
      const sector = position.sector || 'Unknown';
      if (!sectorData[sector]) {
        sectorData[sector] = 0;
      }
      sectorData[sector] += position.market_value;
    });
    
    // Convert to chart data
    Object.entries(sectorData).forEach(([sector, value]) => {
      chartData.labels.push(sector);
      chartData.datasets[0].data.push(value);
    });
    
    // Create card with chart
    const card = new Card({
      title: 'Portfolio Allocation',
      className: 'h-100',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPositions().then(callback);
      }
    });
    
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart
    this.allocationChart = new Chart({
      type: 'pie',
      data: chartData,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'right'
          },
          tooltip: {
            callbacks: {
              label: (context) => {
                const value = context.raw;
                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                const percentage = ((value / total) * 100).toFixed(2);
                return `${this.formatCurrency(value)} (${percentage}%)`;
              }
            }
          }
        }
      }
    });
    
    chartContainer.appendChild(this.allocationChart.render());
  }

  /**
   * Update allocation chart with current data
   */
  updateAllocationChart() {
    if (!this.allocationChart) return;
    
    const container = document.getElementById('positions-allocation-container');
    if (!container) return;
    
    this.renderAllocationChart();
  }

  /**
   * Render positions table
   */
  renderPositionsTable() {
    const container = document.getElementById('positions-table-container');
    if (!container) return;
    
    // Define columns
    const columns = [
      {
        key: 'symbol',
        label: 'Symbol',
        sortable: true
      },
      {
        key: 'quantity',
        label: 'Quantity',
        sortable: true,
        formatter: (value) => value.toLocaleString()
      },
      {
        key: 'entry_price',
        label: 'Entry Price',
        sortable: true,
        formatter: (value) => this.formatCurrency(value)
      },
      {
        key: 'current_price',
        label: 'Current Price',
        sortable: true,
        formatter: (value) => this.formatCurrency(value)
      },
      {
        key: 'market_value',
        label: 'Market Value',
        sortable: true,
        formatter: (value) => this.formatCurrency(value)
      },
      {
        key: 'unrealized_pl',
        label: 'Unrealized P&L',
        sortable: true,
        formatter: (value, row) => {
          const className = this.getValueClass(value);
          return `<span class="${className}">${this.formatCurrency(value)} (${this.formatPercentage(row.unrealized_pl_percent)})</span>`;
        }
      },
      {
        key: 'allocation_percent',
        label: 'Allocation',
        sortable: true,
        formatter: (value) => this.formatPercentage(value)
      },
      {
        key: 'risk_score',
        label: 'Risk',
        sortable: true,
        formatter: (value) => {
          let className = 'badge bg-success';
          if (value > 50) className = 'badge bg-warning';
          if (value > 75) className = 'badge bg-danger';
          return `<span class="${className}">${value.toFixed(2)}</span>`;
        }
      }
    ];
    
    // Create card with table
    const card = new Card({
      title: 'Positions',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPositions().then(callback);
      }
    });
    
    // Create table
    this.positionsTable = new DataTable({
      columns,
      data: this.positions,
      sortable: true,
      filterable: true,
      pageable: true,
      pageSize: 10,
      onRowClick: this.onPositionClick
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(this.positionsTable.render()));
  }

  /**
   * Update positions table with current data
   */
  updatePositionsTable() {
    if (!this.positionsTable) return;
    
    const container = document.getElementById('positions-table-container');
    if (!container) return;
    
    this.renderPositionsTable();
  }

  /**
   * Render risk exposure chart
   */
  renderRiskExposureChart() {
    const container = document.getElementById('positions-risk-container');
    if (!container) return;
    
    // Prepare data for radar chart
    const riskFactors = {
      volatility: 0,
      beta: 0,
      var_95: 0,
      max_drawdown: 0,
      concentration: 0
    };
    
    // Calculate weighted average of risk factors
    let totalWeight = 0;
    this.positions.forEach(position => {
      const weight = position.market_value;
      totalWeight += weight;
      
      Object.keys(riskFactors).forEach(factor => {
        if (position.risk_factors && position.risk_factors[factor] !== undefined) {
          riskFactors[factor] += position.risk_factors[factor] * weight;
        }
      });
    });
    
    // Normalize by total weight
    if (totalWeight > 0) {
      Object.keys(riskFactors).forEach(factor => {
        riskFactors[factor] = riskFactors[factor] / totalWeight;
      });
    }
    
    // Prepare chart data
    const chartData = {
      labels: [
        'Volatility',
        'Beta',
        'Value at Risk (95%)',
        'Max Drawdown',
        'Concentration'
      ],
      datasets: [{
        label: 'Portfolio Risk',
        data: [
          riskFactors.volatility * 100,
          riskFactors.beta * 100,
          riskFactors.var_95 * 100,
          riskFactors.max_drawdown * 100,
          riskFactors.concentration * 100
        ],
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        borderColor: 'rgb(59, 130, 246)',
        pointBackgroundColor: 'rgb(59, 130, 246)',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: 'rgb(59, 130, 246)'
      }]
    };
    
    // Create card with chart
    const card = new Card({
      title: 'Risk Exposure',
      className: 'h-100',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPositions().then(callback);
      }
    });
    
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart
    this.riskExposureChart = new Chart({
      type: 'radar',
      data: chartData,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            min: 0,
            max: 100,
            ticks: {
              stepSize: 20
            }
          }
        }
      }
    });
    
    chartContainer.appendChild(this.riskExposureChart.render());
  }

  /**
   * Update risk exposure chart with current data
   */
  updateRiskExposureChart() {
    if (!this.riskExposureChart) return;
    
    const container = document.getElementById('positions-risk-container');
    if (!container) return;
    
    this.renderRiskExposureChart();
  }
}

export default PositionsDashboard;
