/**
 * Performance Analytics Dashboard Component
 * 
 * Displays portfolio performance metrics with historical comparison charts,
 * benchmark overlay options, and risk-adjusted performance metrics
 */

import apiService from '../services/api.service.js';
import Card from './Card.js';
import Chart from './Chart.js';
import DataTable from './DataTable.js';

class PerformanceAnalyticsDashboard {
  /**
   * Create a new PerformanceAnalyticsDashboard component
   * @param {Object} options - Dashboard options
   * @param {string} options.containerId - Container element ID
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    
    this.performanceMetrics = null;
    this.performanceHistory = [];
    this.container = null;
    this.performanceChart = null;
    this.drawdownChart = null;
    
    this.isLoading = true;
    this.timeframe = '1m';
    this.benchmark = 'SPY';
    this.showBenchmark = true;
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
    await this.loadPerformanceMetrics();
    await this.loadPerformanceHistory();
  }

  /**
   * Render dashboard structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Performance metrics cards (top)
    const metricsContainer = document.createElement('div');
    metricsContainer.className = 'col-span-12';
    metricsContainer.id = 'performance-metrics-container';
    dashboardGrid.appendChild(metricsContainer);
    
    // Performance chart (middle)
    const performanceChartContainer = document.createElement('div');
    performanceChartContainer.className = 'col-span-12';
    performanceChartContainer.id = 'performance-chart-container';
    dashboardGrid.appendChild(performanceChartContainer);
    
    // Drawdown chart (bottom left)
    const drawdownChartContainer = document.createElement('div');
    drawdownChartContainer.className = 'col-span-6';
    drawdownChartContainer.id = 'drawdown-chart-container';
    dashboardGrid.appendChild(drawdownChartContainer);
    
    // Risk metrics (bottom right)
    const riskMetricsContainer = document.createElement('div');
    riskMetricsContainer.className = 'col-span-6';
    riskMetricsContainer.id = 'risk-metrics-container';
    dashboardGrid.appendChild(riskMetricsContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderPerformanceMetrics();
    this.renderPerformanceChart();
    this.renderDrawdownChart();
    this.renderRiskMetrics();
  }

  /**
   * Load performance metrics from API
   */
  async loadPerformanceMetrics() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/analytics/performance');
      this.performanceMetrics = response.data || {};
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading performance metrics:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Load performance history from API
   */
  async loadPerformanceHistory() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const params = {
        timeframe: this.timeframe,
        benchmark: this.benchmark
      };
      
      const response = await apiService.get('/api/analytics/performance/history', params);
      this.performanceHistory = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading performance history:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updatePerformanceMetrics();
    this.updatePerformanceChart();
    this.updateDrawdownChart();
    this.updateRiskMetrics();
  }

  /**
   * Update loading state for all components
   */
  updateLoadingState() {
    // Components will be updated in their respective update methods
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
   * Render performance metrics
   */
  renderPerformanceMetrics() {
    const container = document.getElementById('performance-metrics-container');
    if (!container) return;
    
    // Create metrics cards grid
    const metricsGrid = document.createElement('div');
    metricsGrid.className = 'row g-3';
    
    if (!this.performanceMetrics) {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'col-12 text-center py-5 text-muted';
      placeholder.textContent = 'Loading performance metrics...';
      metricsGrid.appendChild(placeholder);
    } else {
      // Total return card
      const totalReturnCol = document.createElement('div');
      totalReturnCol.className = 'col-md-3';
      
      const totalReturnCard = document.createElement('div');
      totalReturnCard.className = 'stats-card';
      
      const totalReturnTitle = document.createElement('div');
      totalReturnTitle.className = 'stats-card-title';
      totalReturnTitle.textContent = 'Total Return';
      
      const totalReturnValue = document.createElement('div');
      totalReturnValue.className = `stats-card-value ${this.getValueClass(this.performanceMetrics.total_return_percent)}`;
      totalReturnValue.textContent = this.formatPercentage(this.performanceMetrics.total_return_percent);
      
      totalReturnCard.appendChild(totalReturnTitle);
      totalReturnCard.appendChild(totalReturnValue);
      totalReturnCol.appendChild(totalReturnCard);
      metricsGrid.appendChild(totalReturnCol);
      
      // YTD return card
      const ytdReturnCol = document.createElement('div');
      ytdReturnCol.className = 'col-md-3';
      
      const ytdReturnCard = document.createElement('div');
      ytdReturnCard.className = 'stats-card';
      
      const ytdReturnTitle = document.createElement('div');
      ytdReturnTitle.className = 'stats-card-title';
      ytdReturnTitle.textContent = 'YTD Return';
      
      const ytdReturnValue = document.createElement('div');
      ytdReturnValue.className = `stats-card-value ${this.getValueClass(this.performanceMetrics.ytd_return_percent)}`;
      ytdReturnValue.textContent = this.formatPercentage(this.performanceMetrics.ytd_return_percent);
      
      ytdReturnCard.appendChild(ytdReturnTitle);
      ytdReturnCard.appendChild(ytdReturnValue);
      ytdReturnCol.appendChild(ytdReturnCard);
      metricsGrid.appendChild(ytdReturnCol);
      
      // Monthly return card
      const monthlyReturnCol = document.createElement('div');
      monthlyReturnCol.className = 'col-md-3';
      
      const monthlyReturnCard = document.createElement('div');
      monthlyReturnCard.className = 'stats-card';
      
      const monthlyReturnTitle = document.createElement('div');
      monthlyReturnTitle.className = 'stats-card-title';
      monthlyReturnTitle.textContent = 'Monthly Return';
      
      const monthlyReturnValue = document.createElement('div');
      monthlyReturnValue.className = `stats-card-value ${this.getValueClass(this.performanceMetrics.monthly_return_percent)}`;
      monthlyReturnValue.textContent = this.formatPercentage(this.performanceMetrics.monthly_return_percent);
      
      monthlyReturnCard.appendChild(monthlyReturnTitle);
      monthlyReturnCard.appendChild(monthlyReturnValue);
      monthlyReturnCol.appendChild(monthlyReturnCard);
      metricsGrid.appendChild(monthlyReturnCol);
      
      // Daily return card
      const dailyReturnCol = document.createElement('div');
      dailyReturnCol.className = 'col-md-3';
      
      const dailyReturnCard = document.createElement('div');
      dailyReturnCard.className = 'stats-card';
      
      const dailyReturnTitle = document.createElement('div');
      dailyReturnTitle.className = 'stats-card-title';
      dailyReturnTitle.textContent = 'Daily Return';
      
      const dailyReturnValue = document.createElement('div');
      dailyReturnValue.className = `stats-card-value ${this.getValueClass(this.performanceMetrics.daily_return_percent)}`;
      dailyReturnValue.textContent = this.formatPercentage(this.performanceMetrics.daily_return_percent);
      
      dailyReturnCard.appendChild(dailyReturnTitle);
      dailyReturnCard.appendChild(dailyReturnValue);
      dailyReturnCol.appendChild(dailyReturnCard);
      metricsGrid.appendChild(dailyReturnCol);
    }
    
    // Create card with metrics grid
    const card = new Card({
      title: 'Performance Metrics',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPerformanceMetrics().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(metricsGrid));
  }

  /**
   * Update performance metrics with current data
   */
  updatePerformanceMetrics() {
    const container = document.getElementById('performance-metrics-container');
    if (!container) return;
    
    this.renderPerformanceMetrics();
  }

  /**
   * Render performance chart
   */
  renderPerformanceChart() {
    const container = document.getElementById('performance-chart-container');
    if (!container) return;
    
    // Create controls row
    const controlsRow = document.createElement('div');
    controlsRow.className = 'd-flex justify-content-between mb-3';
    
    // Timeframe selector
    const timeframeSelector = document.createElement('div');
    timeframeSelector.className = 'btn-group btn-group-sm';
    
    const timeframes = [
      { value: '1m', label: '1M' },
      { value: '3m', label: '3M' },
      { value: '6m', label: '6M' },
      { value: '1y', label: '1Y' },
      { value: 'ytd', label: 'YTD' },
      { value: 'all', label: 'All' }
    ];
    
    timeframes.forEach(tf => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `btn ${this.timeframe === tf.value ? 'btn-primary' : 'btn-outline-primary'}`;
      button.textContent = tf.label;
      button.addEventListener('click', () => {
        this.timeframe = tf.value;
        this.loadPerformanceHistory();
      });
      
      timeframeSelector.appendChild(button);
    });
    
    // Benchmark selector
    const benchmarkContainer = document.createElement('div');
    benchmarkContainer.className = 'd-flex align-items-center';
    
    const benchmarkCheck = document.createElement('div');
    benchmarkCheck.className = 'form-check form-switch me-2';
    
    const benchmarkCheckInput = document.createElement('input');
    benchmarkCheckInput.className = 'form-check-input';
    benchmarkCheckInput.type = 'checkbox';
    benchmarkCheckInput.id = 'benchmark-toggle';
    benchmarkCheckInput.checked = this.showBenchmark;
    benchmarkCheckInput.addEventListener('change', (e) => {
      this.showBenchmark = e.target.checked;
      this.updatePerformanceChart();
      this.updateDrawdownChart();
    });
    
    const benchmarkCheckLabel = document.createElement('label');
    benchmarkCheckLabel.className = 'form-check-label';
    benchmarkCheckLabel.htmlFor = 'benchmark-toggle';
    benchmarkCheckLabel.textContent = 'Show Benchmark';
    
    benchmarkCheck.appendChild(benchmarkCheckInput);
    benchmarkCheck.appendChild(benchmarkCheckLabel);
    
    const benchmarkSelect = document.createElement('select');
    benchmarkSelect.className = 'form-select form-select-sm ms-2';
    benchmarkSelect.style.width = '100px';
    
    const benchmarks = [
      { value: 'SPY', label: 'S&P 500' },
      { value: 'QQQ', label: 'NASDAQ' },
      { value: 'IWM', label: 'Russell 2000' },
      { value: 'DIA', label: 'Dow Jones' }
    ];
    
    benchmarks.forEach(bm => {
      const option = document.createElement('option');
      option.value = bm.value;
      option.textContent = bm.label;
      option.selected = this.benchmark === bm.value;
      benchmarkSelect.appendChild(option);
    });
    
    benchmarkSelect.addEventListener('change', (e) => {
      this.benchmark = e.target.value;
      this.loadPerformanceHistory();
    });
    
    benchmarkContainer.appendChild(benchmarkCheck);
    benchmarkContainer.appendChild(benchmarkSelect);
    
    controlsRow.appendChild(timeframeSelector);
    controlsRow.appendChild(benchmarkContainer);
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '400px';
    
    // Create content with controls and chart
    const content = document.createElement('div');
    content.appendChild(controlsRow);
    content.appendChild(chartContainer);
    
    // Create card with chart
    const card = new Card({
      title: 'Portfolio Performance',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPerformanceHistory().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
    
    // Create chart if we have history data
    if (this.performanceHistory.length > 0) {
      // Prepare chart data
      const chartData = {
        labels: this.performanceHistory.map(h => new Date(h.date).toLocaleDateString()),
        datasets: [
          {
            label: 'Portfolio',
            data: this.performanceHistory.map(h => h.equity),
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.1
          }
        ]
      };
      
      // Add benchmark if enabled
      if (this.showBenchmark) {
        chartData.datasets.push({
          label: this.benchmark,
          data: this.performanceHistory.map(h => h.benchmark),
          borderColor: 'rgb(107, 114, 128)',
          backgroundColor: 'rgba(107, 114, 128, 0.1)',
          borderWidth: 2,
          fill: false,
          tension: 0.1
        });
      }
      
      // Create chart
      this.performanceChart = new Chart({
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
      
      chartContainer.appendChild(this.performanceChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'No performance history available';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update performance chart with current data
   */
  updatePerformanceChart() {
    if (!this.performanceChart) return;
    
    const container = document.getElementById('performance-chart-container');
    if (!container) return;
    
    // Update chart data
    if (this.performanceChart.chartInstance) {
      // Update datasets
      if (this.showBenchmark) {
        // Add benchmark dataset if not present
        if (this.performanceChart.chartInstance.data.datasets.length === 1) {
          this.performanceChart.chartInstance.data.datasets.push({
            label: this.benchmark,
            data: this.performanceHistory.map(h => h.benchmark),
            borderColor: 'rgb(107, 114, 128)',
            backgroundColor: 'rgba(107, 114, 128, 0.1)',
            borderWidth: 2,
            fill: false,
            tension: 0.1
          });
        } else {
          // Update benchmark data
          this.performanceChart.chartInstance.data.datasets[1].label = this.benchmark;
          this.performanceChart.chartInstance.data.datasets[1].data = this.performanceHistory.map(h => h.benchmark);
        }
      } else {
        // Remove benchmark dataset if present
        if (this.performanceChart.chartInstance.data.datasets.length > 1) {
          this.performanceChart.chartInstance.data.datasets.pop();
        }
      }
      
      this.performanceChart.chartInstance.update();
    } else {
      // Recreate chart if instance doesn't exist
      this.renderPerformanceChart();
    }
  }

  /**
   * Render drawdown chart
   */
  renderDrawdownChart() {
    const container = document.getElementById('drawdown-chart-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Drawdown Analysis',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPerformanceHistory().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have history data
    if (this.performanceHistory.length > 0) {
      // Prepare chart data
      const chartData = {
        labels: this.performanceHistory.map(h => new Date(h.date).toLocaleDateString()),
        datasets: [
          {
            label: 'Portfolio Drawdown',
            data: this.performanceHistory.map(h => h.drawdown),
            borderColor: 'rgb(239, 68, 68)',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            borderWidth: 2,
            fill: true
          }
        ]
      };
      
      // Add benchmark if enabled
      if (this.showBenchmark) {
        chartData.datasets.push({
          label: `${this.benchmark} Drawdown`,
          data: this.performanceHistory.map(h => h.benchmark_drawdown),
          borderColor: 'rgb(107, 114, 128)',
          backgroundColor: 'rgba(107, 114, 128, 0.1)',
          borderWidth: 2,
          fill: false
        });
      }
      
      // Create chart
      this.drawdownChart = new Chart({
        type: 'line',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              ticks: {
                callback: (value) => this.formatPercentage(value)
              },
              // Invert y-axis for drawdown (negative is down)
              reverse: true
            }
          },
          plugins: {
            tooltip: {
              callbacks: {
                label: (context) => {
                  const value = context.raw;
                  return `${context.dataset.label}: ${this.formatPercentage(value)}`;
                }
              }
            }
          }
        }
      });
      
      chartContainer.appendChild(this.drawdownChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'No drawdown data available';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update drawdown chart with current data
   */
  updateDrawdownChart() {
    if (!this.drawdownChart) return;
    
    const container = document.getElementById('drawdown-chart-container');
    if (!container) return;
    
    // Update chart data
    if (this.drawdownChart.chartInstance) {
      // Update datasets
      if (this.showBenchmark) {
        // Add benchmark dataset if not present
        if (this.drawdownChart.chartInstance.data.datasets.length === 1) {
          this.drawdownChart.chartInstance.data.datasets.push({
            label: `${this.benchmark} Drawdown`,
            data: this.performanceHistory.map(h => h.benchmark_drawdown),
            borderColor: 'rgb(107, 114, 128)',
            backgroundColor: 'rgba(107, 114, 128, 0.1)',
            borderWidth: 2,
            fill: false
          });
        } else {
          // Update benchmark data
          this.drawdownChart.chartInstance.data.datasets[1].label = `${this.benchmark} Drawdown`;
          this.drawdownChart.chartInstance.data.datasets[1].data = this.performanceHistory.map(h => h.benchmark_drawdown);
        }
      } else {
        // Remove benchmark dataset if present
        if (this.drawdownChart.chartInstance.data.datasets.length > 1) {
          this.drawdownChart.chartInstance.data.datasets.pop();
        }
      }
      
      this.drawdownChart.chartInstance.update();
    } else {
      // Recreate chart if instance doesn't exist
      this.renderDrawdownChart();
    }
  }

  /**
   * Render risk metrics
   */
  renderRiskMetrics() {
    const container = document.getElementById('risk-metrics-container');
    if (!container) return;
    
    // Create content
    const content = document.createElement('div');
    
    if (!this.performanceMetrics) {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Loading risk metrics...';
      content.appendChild(placeholder);
    } else {
      // Create metrics table
      const table = document.createElement('table');
      table.className = 'table table-sm';
      
      // Table body
      const tbody = document.createElement('tbody');
      
      // Helper function to add a metric row
      const addMetricRow = (name, value, description = '') => {
        const row = document.createElement('tr');
        
        const nameCell = document.createElement('td');
        nameCell.className = 'fw-bold';
        nameCell.textContent = name;
        
        const valueCell = document.createElement('td');
        valueCell.className = 'text-end';
        valueCell.textContent = value;
        
        row.appendChild(nameCell);
        row.appendChild(valueCell);
        
        // Add description row if provided
        if (description) {
          const descRow = document.createElement('tr');
          
          const descCell = document.createElement('td');
          descCell.colSpan = 2;
          descCell.className = 'text-muted small';
          descCell.textContent = description;
          
          descRow.appendChild(descCell);
          tbody.appendChild(row);
          tbody.appendChild(descRow);
        } else {
          tbody.appendChild(row);
        }
      };
      
      // Add metrics
      addMetricRow(
        'Sharpe Ratio',
        this.performanceMetrics.sharpe_ratio.toFixed(2),
        'Risk-adjusted return relative to risk-free rate. Higher is better.'
      );
      
      addMetricRow(
        'Sortino Ratio',
        this.performanceMetrics.sortino_ratio.toFixed(2),
        'Similar to Sharpe but only penalizes downside volatility.'
      );
      
      addMetricRow(
        'Max Drawdown',
        this.formatPercentage(this.performanceMetrics.max_drawdown_percent),
        'Largest peak-to-trough decline in portfolio value.'
      );
      
      addMetricRow(
        'Volatility',
        this.formatPercentage(this.performanceMetrics.volatility),
        'Standard deviation of returns, measuring portfolio risk.'
      );
      
      addMetricRow(
        'Alpha',
        this.formatPercentage(this.performanceMetrics.alpha),
        'Excess return compared to benchmark, adjusted for risk.'
      );
      
      addMetricRow(
        'Beta',
        this.performanceMetrics.beta.toFixed(2),
        'Measure of portfolio volatility compared to the market.'
      );
      
      addMetricRow(
        'Win Rate',
        this.formatPercentage(this.performanceMetrics.win_rate),
        'Percentage of profitable trades.'
      );
      
      addMetricRow(
        'Profit Factor',
        this.performanceMetrics.profit_factor.toFixed(2),
        'Ratio of gross profits to gross losses. Higher is better.'
      );
      
      table.appendChild(tbody);
      content.appendChild(table);
    }
    
    // Create card with content
    const card = new Card({
      title: 'Risk-Adjusted Metrics',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPerformanceMetrics().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
  }

  /**
   * Update risk metrics with current data
   */
  updateRiskMetrics() {
    const container = document.getElementById('risk-metrics-container');
    if (!container) return;
    
    this.renderRiskMetrics();
  }
}

export default PerformanceAnalyticsDashboard;
