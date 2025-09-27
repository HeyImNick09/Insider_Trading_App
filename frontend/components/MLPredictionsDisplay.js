/**
 * ML Predictions Display Component
 * 
 * Displays machine learning predictions with confidence intervals,
 * historical accuracy metrics, and correlation with insider signals
 */

import apiService from '../services/api.service.js';
import Card from './Card.js';
import Chart from './Chart.js';
import DataTable from './DataTable.js';

class MLPredictionsDisplay {
  /**
   * Create a new MLPredictionsDisplay component
   * @param {Object} options - Display options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onPredictionClick - Prediction click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onPredictionClick = options.onPredictionClick;
    
    this.predictions = [];
    this.modelPerformance = [];
    this.selectedModel = null;
    this.container = null;
    this.predictionsTable = null;
    this.confidenceChart = null;
    this.accuracyChart = null;
    
    this.isLoading = true;
    this.filters = {
      minConfidence: 0,
      timeHorizon: 'all',
      models: []
    };
  }

  /**
   * Initialize display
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
    await this.loadPredictions();
    await this.loadModelPerformance();
  }

  /**
   * Render display structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Predictions table (top)
    const predictionsTableContainer = document.createElement('div');
    predictionsTableContainer.className = 'col-span-12';
    predictionsTableContainer.id = 'ml-predictions-table-container';
    dashboardGrid.appendChild(predictionsTableContainer);
    
    // Confidence intervals chart (bottom left)
    const confidenceChartContainer = document.createElement('div');
    confidenceChartContainer.className = 'col-span-6';
    confidenceChartContainer.id = 'ml-confidence-chart-container';
    dashboardGrid.appendChild(confidenceChartContainer);
    
    // Model accuracy chart (bottom right)
    const accuracyChartContainer = document.createElement('div');
    accuracyChartContainer.className = 'col-span-6';
    accuracyChartContainer.id = 'ml-accuracy-chart-container';
    dashboardGrid.appendChild(accuracyChartContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderPredictionsTable();
    this.renderConfidenceChart();
    this.renderAccuracyChart();
  }

  /**
   * Load predictions data from API
   */
  async loadPredictions() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      // Build query parameters based on filters
      const params = {};
      
      if (this.filters.minConfidence > 0) {
        params.min_confidence = this.filters.minConfidence;
      }
      
      if (this.filters.timeHorizon !== 'all') {
        params.time_horizon = this.filters.timeHorizon;
      }
      
      if (this.filters.models.length > 0) {
        params.models = this.filters.models.join(',');
      }
      
      const response = await apiService.get('/api/ml/predictions', params);
      this.predictions = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading predictions:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Load model performance data from API
   */
  async loadModelPerformance() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/ml/performance');
      this.modelPerformance = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading model performance:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updatePredictionsTable();
    this.updateConfidenceChart();
    this.updateAccuracyChart();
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
      minimumFractionDigits: 1,
      maximumFractionDigits: 1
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
   * Get confidence CSS class based on level
   * @param {number} confidence - Confidence level (0-100)
   * @returns {string} - CSS class name
   */
  getConfidenceClass(confidence) {
    if (confidence >= 80) return 'text-success';
    if (confidence >= 60) return 'text-primary';
    if (confidence >= 40) return 'text-warning';
    return 'text-danger';
  }

  /**
   * Render predictions table
   */
  renderPredictionsTable() {
    const container = document.getElementById('ml-predictions-table-container');
    if (!container) return;
    
    // Create filter controls
    const filterControls = document.createElement('div');
    filterControls.className = 'row g-3 mb-3';
    
    // Confidence filter
    const confidenceCol = document.createElement('div');
    confidenceCol.className = 'col-md-3';
    
    const confidenceGroup = document.createElement('div');
    confidenceGroup.className = 'form-group';
    
    const confidenceLabel = document.createElement('label');
    confidenceLabel.className = 'form-label';
    confidenceLabel.textContent = 'Min Confidence';
    
    const confidenceSelect = document.createElement('select');
    confidenceSelect.className = 'form-select';
    
    const confidenceOptions = [
      { value: 0, label: 'All' },
      { value: 50, label: '50%+' },
      { value: 70, label: '70%+' },
      { value: 90, label: '90%+' }
    ];
    
    confidenceOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.minConfidence === option.value;
      confidenceSelect.appendChild(optionElement);
    });
    
    confidenceSelect.addEventListener('change', (e) => {
      this.filters.minConfidence = parseInt(e.target.value, 10);
      this.loadPredictions();
    });
    
    confidenceGroup.appendChild(confidenceLabel);
    confidenceGroup.appendChild(confidenceSelect);
    confidenceCol.appendChild(confidenceGroup);
    filterControls.appendChild(confidenceCol);
    
    // Time horizon filter
    const horizonCol = document.createElement('div');
    horizonCol.className = 'col-md-3';
    
    const horizonGroup = document.createElement('div');
    horizonGroup.className = 'form-group';
    
    const horizonLabel = document.createElement('label');
    horizonLabel.className = 'form-label';
    horizonLabel.textContent = 'Time Horizon';
    
    const horizonSelect = document.createElement('select');
    horizonSelect.className = 'form-select';
    
    const horizonOptions = [
      { value: 'all', label: 'All' },
      { value: 'short', label: 'Short Term (< 1 week)' },
      { value: 'medium', label: 'Medium Term (1-4 weeks)' },
      { value: 'long', label: 'Long Term (> 1 month)' }
    ];
    
    horizonOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.timeHorizon === option.value;
      horizonSelect.appendChild(optionElement);
    });
    
    horizonSelect.addEventListener('change', (e) => {
      this.filters.timeHorizon = e.target.value;
      this.loadPredictions();
    });
    
    horizonGroup.appendChild(horizonLabel);
    horizonGroup.appendChild(horizonSelect);
    horizonCol.appendChild(horizonGroup);
    filterControls.appendChild(horizonCol);
    
    // Model filter
    const modelCol = document.createElement('div');
    modelCol.className = 'col-md-4';
    
    const modelGroup = document.createElement('div');
    modelGroup.className = 'form-group';
    
    const modelLabel = document.createElement('label');
    modelLabel.className = 'form-label';
    modelLabel.textContent = 'Models';
    
    const modelSelect = document.createElement('select');
    modelSelect.className = 'form-select';
    modelSelect.multiple = true;
    
    // Get unique models from predictions
    const models = [...new Set(this.predictions.map(p => p.model_name))];
    
    models.forEach(model => {
      const optionElement = document.createElement('option');
      optionElement.value = model;
      optionElement.textContent = model;
      optionElement.selected = this.filters.models.includes(model);
      modelSelect.appendChild(optionElement);
    });
    
    modelSelect.addEventListener('change', (e) => {
      this.filters.models = Array.from(e.target.selectedOptions).map(option => option.value);
      this.loadPredictions();
    });
    
    modelGroup.appendChild(modelLabel);
    modelGroup.appendChild(modelSelect);
    modelCol.appendChild(modelGroup);
    filterControls.appendChild(modelCol);
    
    // Reset button
    const buttonCol = document.createElement('div');
    buttonCol.className = 'col-md-2 d-flex align-items-end';
    
    const resetButton = document.createElement('button');
    resetButton.type = 'button';
    resetButton.className = 'btn btn-outline-secondary';
    resetButton.textContent = 'Reset Filters';
    resetButton.addEventListener('click', () => {
      this.filters = {
        minConfidence: 0,
        timeHorizon: 'all',
        models: []
      };
      
      this.loadPredictions();
    });
    
    buttonCol.appendChild(resetButton);
    filterControls.appendChild(buttonCol);
    
    // Define columns
    const columns = [
      {
        key: 'symbol',
        label: 'Symbol',
        sortable: true
      },
      {
        key: 'model_name',
        label: 'Model',
        sortable: true
      },
      {
        key: 'prediction',
        label: 'Prediction',
        sortable: true,
        formatter: (value) => {
          const direction = value > 0 ? 'up' : value < 0 ? 'down' : 'neutral';
          const className = direction === 'up' ? 'text-success' : direction === 'down' ? 'text-danger' : 'text-muted';
          const icon = direction === 'up' ? 'bi-arrow-up-circle-fill' : direction === 'down' ? 'bi-arrow-down-circle-fill' : 'bi-dash-circle-fill';
          
          return `<span class="${className}"><i class="bi ${icon}"></i> ${this.formatPercentage(Math.abs(value))}</span>`;
        }
      },
      {
        key: 'confidence',
        label: 'Confidence',
        sortable: true,
        formatter: (value) => {
          const className = this.getConfidenceClass(value);
          return `<span class="${className}">${this.formatPercentage(value)}</span>`;
        }
      },
      {
        key: 'confidence_interval_lower',
        label: 'CI Lower',
        sortable: true,
        formatter: (value) => this.formatPercentage(value)
      },
      {
        key: 'confidence_interval_upper',
        label: 'CI Upper',
        sortable: true,
        formatter: (value) => this.formatPercentage(value)
      },
      {
        key: 'time_horizon',
        label: 'Time Horizon',
        sortable: true
      },
      {
        key: 'historical_accuracy',
        label: 'Accuracy',
        sortable: true,
        formatter: (value) => this.formatPercentage(value)
      },
      {
        key: 'expires_at',
        label: 'Expires',
        sortable: true,
        formatter: (value) => new Date(value).toLocaleDateString()
      }
    ];
    
    // Create content with filters and table
    const content = document.createElement('div');
    content.appendChild(filterControls);
    
    // Create card with table
    const card = new Card({
      title: 'ML Predictions',
      subtitle: `${this.predictions.length} predictions`,
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPredictions().then(callback);
      }
    });
    
    // Create table
    this.predictionsTable = new DataTable({
      columns,
      data: this.predictions,
      sortable: true,
      filterable: true,
      pageable: true,
      pageSize: 10,
      onRowClick: this.onPredictionClick
    });
    
    content.appendChild(this.predictionsTable.render());
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
  }

  /**
   * Update predictions table with current data
   */
  updatePredictionsTable() {
    const container = document.getElementById('ml-predictions-table-container');
    if (!container) return;
    
    this.renderPredictionsTable();
  }

  /**
   * Render confidence intervals chart
   */
  renderConfidenceChart() {
    const container = document.getElementById('ml-confidence-chart-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Prediction Confidence Intervals',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadPredictions().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have predictions
    if (this.predictions.length > 0) {
      // Get top 10 predictions by confidence
      const topPredictions = [...this.predictions]
        .sort((a, b) => b.confidence - a.confidence)
        .slice(0, 10);
      
      // Prepare chart data
      const chartData = {
        labels: topPredictions.map(p => p.symbol),
        datasets: [
          {
            label: 'Prediction',
            data: topPredictions.map(p => p.prediction),
            backgroundColor: topPredictions.map(p => 
              p.prediction > 0 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(239, 68, 68, 0.7)'
            ),
            borderColor: topPredictions.map(p => 
              p.prediction > 0 ? 'rgb(16, 185, 129)' : 'rgb(239, 68, 68)'
            ),
            borderWidth: 1,
            type: 'bar'
          },
          {
            label: 'Lower Bound',
            data: topPredictions.map(p => p.confidence_interval_lower),
            backgroundColor: 'rgba(107, 114, 128, 0.2)',
            borderColor: 'rgb(107, 114, 128)',
            borderWidth: 1,
            type: 'line',
            pointStyle: 'circle',
            pointRadius: 3,
            fill: false
          },
          {
            label: 'Upper Bound',
            data: topPredictions.map(p => p.confidence_interval_upper),
            backgroundColor: 'rgba(107, 114, 128, 0.2)',
            borderColor: 'rgb(107, 114, 128)',
            borderWidth: 1,
            type: 'line',
            pointStyle: 'circle',
            pointRadius: 3,
            fill: false
          }
        ]
      };
      
      // Create chart
      this.confidenceChart = new Chart({
        type: 'bar',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              ticks: {
                callback: (value) => this.formatPercentage(value)
              }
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
      
      chartContainer.appendChild(this.confidenceChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'No prediction data available';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update confidence chart with current data
   */
  updateConfidenceChart() {
    const container = document.getElementById('ml-confidence-chart-container');
    if (!container) return;
    
    this.renderConfidenceChart();
  }

  /**
   * Render model accuracy chart
   */
  renderAccuracyChart() {
    const container = document.getElementById('ml-accuracy-chart-container');
    if (!container) return;
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create card with chart
    const card = new Card({
      title: 'Model Performance Metrics',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadModelPerformance().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart if we have model performance data
    if (this.modelPerformance.length > 0) {
      // Prepare chart data
      const chartData = {
        labels: this.modelPerformance.map(p => p.model_name),
        datasets: [
          {
            label: 'Accuracy',
            data: this.modelPerformance.map(p => p.accuracy * 100),
            backgroundColor: 'rgba(59, 130, 246, 0.7)',
            borderColor: 'rgb(59, 130, 246)',
            borderWidth: 1
          },
          {
            label: 'Precision',
            data: this.modelPerformance.map(p => p.precision * 100),
            backgroundColor: 'rgba(16, 185, 129, 0.7)',
            borderColor: 'rgb(16, 185, 129)',
            borderWidth: 1
          },
          {
            label: 'Recall',
            data: this.modelPerformance.map(p => p.recall * 100),
            backgroundColor: 'rgba(245, 158, 11, 0.7)',
            borderColor: 'rgb(245, 158, 11)',
            borderWidth: 1
          },
          {
            label: 'F1 Score',
            data: this.modelPerformance.map(p => p.f1_score * 100),
            backgroundColor: 'rgba(139, 92, 246, 0.7)',
            borderColor: 'rgb(139, 92, 246)',
            borderWidth: 1
          }
        ]
      };
      
      // Create chart
      this.accuracyChart = new Chart({
        type: 'bar',
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              min: 0,
              max: 100,
              ticks: {
                callback: (value) => this.formatPercentage(value)
              }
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
      
      chartContainer.appendChild(this.accuracyChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'No model performance data available';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update accuracy chart with current data
   */
  updateAccuracyChart() {
    const container = document.getElementById('ml-accuracy-chart-container');
    if (!container) return;
    
    this.renderAccuracyChart();
  }
}

export default MLPredictionsDisplay;
