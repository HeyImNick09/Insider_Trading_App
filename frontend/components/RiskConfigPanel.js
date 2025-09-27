/**
 * Risk Configuration Panel Component
 * 
 * Implements risk management controls with adjustable parameters and
 * visual indicators for current risk levels
 */

import apiService from '../services/api.service.js';
import Card from './Card.js';
import Chart from './Chart.js';

class RiskConfigPanel {
  /**
   * Create a new RiskConfigPanel component
   * @param {Object} options - Panel options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onConfigChange - Config change callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onConfigChange = options.onConfigChange;
    
    this.riskConfig = null;
    this.container = null;
    this.riskRadarChart = null;
    
    this.isLoading = true;
    this.isDirty = false;
  }

  /**
   * Initialize panel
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
    await this.loadRiskConfig();
  }

  /**
   * Render panel structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Risk configuration form (left)
    const configFormContainer = document.createElement('div');
    configFormContainer.className = 'col-span-8';
    configFormContainer.id = 'risk-config-form-container';
    dashboardGrid.appendChild(configFormContainer);
    
    // Risk visualization (right)
    const riskVisualizationContainer = document.createElement('div');
    riskVisualizationContainer.className = 'col-span-4';
    riskVisualizationContainer.id = 'risk-visualization-container';
    dashboardGrid.appendChild(riskVisualizationContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderConfigForm();
    this.renderRiskVisualization();
  }

  /**
   * Load risk configuration from API
   */
  async loadRiskConfig() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/v1/risk/config');
      this.riskConfig = response.data || this.getDefaultConfig();
      
      this.isLoading = false;
      this.isDirty = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading risk configuration:', error);
      this.riskConfig = this.getDefaultConfig();
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Save risk configuration to API
   */
  async saveRiskConfig() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      await apiService.put('/api/v1/risk/config', this.riskConfig);
      
      this.isLoading = false;
      this.isDirty = false;
      this.updateComponents();
      
      // Notify about config change
      if (this.onConfigChange) {
        this.onConfigChange(this.riskConfig);
      }
      
      // Show success message
      this.showMessage('Risk configuration saved successfully', 'success');
    } catch (error) {
      console.error('Error saving risk configuration:', error);
      this.isLoading = false;
      this.updateLoadingState();
      
      // Show error message
      this.showMessage('Error saving risk configuration', 'danger');
    }
  }

  /**
   * Get default risk configuration
   * @returns {Object} - Default configuration
   */
  getDefaultConfig() {
    return {
      max_position_size: 5000,
      max_position_size_percent: 5,
      max_sector_exposure: 25000,
      max_sector_exposure_percent: 25,
      stop_loss_percent: 5,
      trailing_stop_percent: 3,
      take_profit_percent: 10,
      max_daily_loss: 1000,
      max_daily_loss_percent: 2,
      circuit_breaker_threshold: 5,
      risk_per_trade: 1,
      risk_reward_ratio: 2,
      position_sizing_method: 'fixed'
    };
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateConfigForm();
    this.updateRiskVisualization();
  }

  /**
   * Update loading state for all components
   */
  updateLoadingState() {
    // Components will be updated in their respective update methods
  }

  /**
   * Show message to user
   * @param {string} message - Message text
   * @param {string} type - Message type (success, danger, warning, info)
   */
  showMessage(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.textContent = message;
    
    const closeButton = document.createElement('button');
    closeButton.type = 'button';
    closeButton.className = 'btn-close';
    closeButton.setAttribute('data-bs-dismiss', 'alert');
    closeButton.setAttribute('aria-label', 'Close');
    
    alertDiv.appendChild(closeButton);
    
    // Insert at top of container
    this.container.insertBefore(alertDiv, this.container.firstChild);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
      alertDiv.classList.remove('show');
      setTimeout(() => alertDiv.remove(), 150);
    }, 5000);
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
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(value);
  }

  /**
   * Render configuration form
   */
  renderConfigForm() {
    const container = document.getElementById('risk-config-form-container');
    if (!container) return;
    
    // Create form
    const form = document.createElement('form');
    form.id = 'risk-config-form';
    
    if (!this.riskConfig) {
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Loading risk configuration...';
      form.appendChild(placeholder);
    } else {
      // Create form sections
      const positionSizingSection = this.createFormSection('Position Sizing', [
        {
          id: 'max_position_size',
          label: 'Maximum Position Size',
          type: 'currency',
          value: this.riskConfig.max_position_size,
          min: 100,
          max: 100000,
          step: 100,
          help: 'Maximum amount to allocate to a single position'
        },
        {
          id: 'max_position_size_percent',
          label: 'Maximum Position Size (%)',
          type: 'percentage',
          value: this.riskConfig.max_position_size_percent,
          min: 1,
          max: 50,
          step: 1,
          help: 'Maximum percentage of account to allocate to a single position'
        },
        {
          id: 'max_sector_exposure',
          label: 'Maximum Sector Exposure',
          type: 'currency',
          value: this.riskConfig.max_sector_exposure,
          min: 1000,
          max: 500000,
          step: 1000,
          help: 'Maximum amount to allocate to a single sector'
        },
        {
          id: 'max_sector_exposure_percent',
          label: 'Maximum Sector Exposure (%)',
          type: 'percentage',
          value: this.riskConfig.max_sector_exposure_percent,
          min: 5,
          max: 80,
          step: 5,
          help: 'Maximum percentage of account to allocate to a single sector'
        },
        {
          id: 'position_sizing_method',
          label: 'Position Sizing Method',
          type: 'select',
          value: this.riskConfig.position_sizing_method,
          options: [
            { value: 'fixed', label: 'Fixed Dollar Amount' },
            { value: 'percent', label: 'Percentage of Account' },
            { value: 'volatility', label: 'Volatility Adjusted' },
            { value: 'kelly', label: 'Kelly Criterion' }
          ],
          help: 'Method used to calculate position sizes'
        }
      ]);
      
      const stopLossSection = this.createFormSection('Stop Loss & Take Profit', [
        {
          id: 'stop_loss_percent',
          label: 'Stop Loss (%)',
          type: 'percentage',
          value: this.riskConfig.stop_loss_percent,
          min: 1,
          max: 20,
          step: 0.5,
          help: 'Default stop loss percentage'
        },
        {
          id: 'trailing_stop_percent',
          label: 'Trailing Stop (%)',
          type: 'percentage',
          value: this.riskConfig.trailing_stop_percent,
          min: 1,
          max: 15,
          step: 0.5,
          help: 'Default trailing stop percentage'
        },
        {
          id: 'take_profit_percent',
          label: 'Take Profit (%)',
          type: 'percentage',
          value: this.riskConfig.take_profit_percent,
          min: 2,
          max: 50,
          step: 1,
          help: 'Default take profit percentage'
        },
        {
          id: 'risk_reward_ratio',
          label: 'Risk/Reward Ratio',
          type: 'number',
          value: this.riskConfig.risk_reward_ratio,
          min: 1,
          max: 5,
          step: 0.1,
          help: 'Target risk/reward ratio for trades'
        }
      ]);
      
      const riskManagementSection = this.createFormSection('Risk Management', [
        {
          id: 'max_daily_loss',
          label: 'Maximum Daily Loss',
          type: 'currency',
          value: this.riskConfig.max_daily_loss,
          min: 100,
          max: 10000,
          step: 100,
          help: 'Maximum allowed loss in a single day'
        },
        {
          id: 'max_daily_loss_percent',
          label: 'Maximum Daily Loss (%)',
          type: 'percentage',
          value: this.riskConfig.max_daily_loss_percent,
          min: 0.5,
          max: 10,
          step: 0.5,
          help: 'Maximum allowed loss in a single day as percentage of account'
        },
        {
          id: 'circuit_breaker_threshold',
          label: 'Circuit Breaker Threshold (%)',
          type: 'percentage',
          value: this.riskConfig.circuit_breaker_threshold,
          min: 1,
          max: 10,
          step: 0.5,
          help: 'Percentage loss that triggers trading halt'
        },
        {
          id: 'risk_per_trade',
          label: 'Risk Per Trade (%)',
          type: 'percentage',
          value: this.riskConfig.risk_per_trade,
          min: 0.1,
          max: 5,
          step: 0.1,
          help: 'Percentage of account to risk on each trade'
        }
      ]);
      
      // Add sections to form
      form.appendChild(positionSizingSection);
      form.appendChild(stopLossSection);
      form.appendChild(riskManagementSection);
      
      // Add save button
      const buttonRow = document.createElement('div');
      buttonRow.className = 'row mt-4';
      
      const buttonCol = document.createElement('div');
      buttonCol.className = 'col-12 d-flex justify-content-between';
      
      const resetButton = document.createElement('button');
      resetButton.type = 'button';
      resetButton.className = 'btn btn-outline-secondary';
      resetButton.textContent = 'Reset to Defaults';
      resetButton.addEventListener('click', () => {
        if (confirm('Are you sure you want to reset to default values?')) {
          this.riskConfig = this.getDefaultConfig();
          this.isDirty = true;
          this.updateComponents();
        }
      });
      
      const saveButton = document.createElement('button');
      saveButton.type = 'button';
      saveButton.className = 'btn btn-primary';
      saveButton.textContent = 'Save Configuration';
      saveButton.disabled = !this.isDirty;
      saveButton.addEventListener('click', () => {
        this.saveRiskConfig();
      });
      
      buttonCol.appendChild(resetButton);
      buttonCol.appendChild(saveButton);
      buttonRow.appendChild(buttonCol);
      form.appendChild(buttonRow);
    }
    
    // Create card with form
    const card = new Card({
      title: 'Risk Configuration',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadRiskConfig().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(form));
  }

  /**
   * Create a form section
   * @param {string} title - Section title
   * @param {Array} fields - Fields configuration
   * @returns {HTMLElement} - Form section element
   */
  createFormSection(title, fields) {
    const section = document.createElement('div');
    section.className = 'mb-4';
    
    // Section title
    const sectionTitle = document.createElement('h5');
    sectionTitle.className = 'mb-3';
    sectionTitle.textContent = title;
    section.appendChild(sectionTitle);
    
    // Create fields
    const row = document.createElement('div');
    row.className = 'row g-3';
    
    fields.forEach(field => {
      const col = document.createElement('div');
      col.className = 'col-md-6';
      
      const formGroup = document.createElement('div');
      formGroup.className = 'mb-3';
      
      // Label
      const label = document.createElement('label');
      label.className = 'form-label';
      label.htmlFor = field.id;
      label.textContent = field.label;
      formGroup.appendChild(label);
      
      // Input
      let input;
      
      if (field.type === 'select') {
        input = document.createElement('select');
        input.className = 'form-select';
        
        field.options.forEach(option => {
          const optionElement = document.createElement('option');
          optionElement.value = option.value;
          optionElement.textContent = option.label;
          optionElement.selected = field.value === option.value;
          input.appendChild(optionElement);
        });
      } else {
        input = document.createElement('input');
        input.type = 'range';
        input.className = 'form-range';
        input.min = field.min;
        input.max = field.max;
        input.step = field.step;
        input.value = field.value;
      }
      
      input.id = field.id;
      
      // Value display
      let valueDisplay;
      if (field.type !== 'select') {
        valueDisplay = document.createElement('div');
        valueDisplay.className = 'd-flex justify-content-between small text-muted mb-1';
        
        const minLabel = document.createElement('span');
        minLabel.textContent = field.type === 'currency' ? 
          this.formatCurrency(field.min) : 
          field.type === 'percentage' ? 
            this.formatPercentage(field.min) : 
            field.min;
        
        const currentValue = document.createElement('span');
        currentValue.className = 'fw-bold';
        currentValue.textContent = field.type === 'currency' ? 
          this.formatCurrency(field.value) : 
          field.type === 'percentage' ? 
            this.formatPercentage(field.value) : 
            field.value;
        currentValue.id = `${field.id}-value`;
        
        const maxLabel = document.createElement('span');
        maxLabel.textContent = field.type === 'currency' ? 
          this.formatCurrency(field.max) : 
          field.type === 'percentage' ? 
            this.formatPercentage(field.max) : 
            field.max;
        
        valueDisplay.appendChild(minLabel);
        valueDisplay.appendChild(currentValue);
        valueDisplay.appendChild(maxLabel);
        
        formGroup.appendChild(valueDisplay);
      }
      
      // Add input
      formGroup.appendChild(input);
      
      // Help text
      if (field.help) {
        const helpText = document.createElement('div');
        helpText.className = 'form-text small';
        helpText.textContent = field.help;
        formGroup.appendChild(helpText);
      }
      
      // Add event listener
      input.addEventListener('input', (e) => {
        const value = field.type === 'select' ? 
          e.target.value : 
          parseFloat(e.target.value);
        
        this.riskConfig[field.id] = value;
        this.isDirty = true;
        
        // Update value display
        if (valueDisplay) {
          const valueElement = document.getElementById(`${field.id}-value`);
          if (valueElement) {
            valueElement.textContent = field.type === 'currency' ? 
              this.formatCurrency(value) : 
              field.type === 'percentage' ? 
                this.formatPercentage(value) : 
                value;
          }
        }
        
        // Update save button
        const saveButton = document.querySelector('#risk-config-form button.btn-primary');
        if (saveButton) {
          saveButton.disabled = false;
        }
        
        // Update visualization
        this.updateRiskVisualization();
      });
      
      col.appendChild(formGroup);
      row.appendChild(col);
    });
    
    section.appendChild(row);
    return section;
  }

  /**
   * Update configuration form with current data
   */
  updateConfigForm() {
    const container = document.getElementById('risk-config-form-container');
    if (!container) return;
    
    this.renderConfigForm();
  }

  /**
   * Render risk visualization
   */
  renderRiskVisualization() {
    const container = document.getElementById('risk-visualization-container');
    if (!container) return;
    
    // Create visualization content
    const content = document.createElement('div');
    
    // Risk radar chart
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    content.appendChild(chartContainer);
    
    // Risk summary
    const summaryContainer = document.createElement('div');
    summaryContainer.className = 'mt-4';
    summaryContainer.id = 'risk-summary-container';
    
    // Create risk summary
    if (this.riskConfig) {
      this.updateRiskSummary(summaryContainer);
    }
    
    content.appendChild(summaryContainer);
    
    // Create card with visualization
    const card = new Card({
      title: 'Risk Visualization',
      loading: this.isLoading
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
    
    // Create chart if we have config data
    if (this.riskConfig) {
      // Calculate risk metrics
      const riskMetrics = this.calculateRiskMetrics();
      
      // Prepare chart data
      const chartData = {
        labels: [
          'Position Size',
          'Sector Exposure',
          'Stop Loss',
          'Daily Loss',
          'Circuit Breaker',
          'Risk/Reward'
        ],
        datasets: [{
          label: 'Risk Profile',
          data: [
            riskMetrics.positionSizeRisk,
            riskMetrics.sectorExposureRisk,
            riskMetrics.stopLossRisk,
            riskMetrics.dailyLossRisk,
            riskMetrics.circuitBreakerRisk,
            riskMetrics.riskRewardRisk
          ],
          backgroundColor: 'rgba(59, 130, 246, 0.2)',
          borderColor: 'rgb(59, 130, 246)',
          pointBackgroundColor: 'rgb(59, 130, 246)',
          pointBorderColor: '#fff',
          pointHoverBackgroundColor: '#fff',
          pointHoverBorderColor: 'rgb(59, 130, 246)'
        }]
      };
      
      // Create chart
      this.riskRadarChart = new Chart({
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
      
      chartContainer.appendChild(this.riskRadarChart.render());
    }
  }

  /**
   * Calculate risk metrics based on configuration
   * @returns {Object} - Risk metrics
   */
  calculateRiskMetrics() {
    // These calculations are simplified for demonstration
    // In a real application, these would be more sophisticated
    
    // Position size risk (higher % = higher risk)
    const positionSizeRisk = Math.min(100, (this.riskConfig.max_position_size_percent / 0.25) * 100);
    
    // Sector exposure risk (higher % = higher risk)
    const sectorExposureRisk = Math.min(100, (this.riskConfig.max_sector_exposure_percent / 0.5) * 100);
    
    // Stop loss risk (lower % = higher risk)
    const stopLossRisk = Math.min(100, 100 - ((this.riskConfig.stop_loss_percent / 0.1) * 100));
    
    // Daily loss risk (higher % = higher risk)
    const dailyLossRisk = Math.min(100, (this.riskConfig.max_daily_loss_percent / 0.05) * 100);
    
    // Circuit breaker risk (higher % = higher risk)
    const circuitBreakerRisk = Math.min(100, 100 - ((this.riskConfig.circuit_breaker_threshold / 0.1) * 100));
    
    // Risk/reward risk (lower ratio = higher risk)
    const riskRewardRisk = Math.min(100, 100 - ((this.riskConfig.risk_reward_ratio / 0.05) * 100));
    
    return {
      positionSizeRisk,
      sectorExposureRisk,
      stopLossRisk,
      dailyLossRisk,
      circuitBreakerRisk,
      riskRewardRisk,
      
      // Overall risk score (average of all metrics)
      overallRisk: (
        positionSizeRisk +
        sectorExposureRisk +
        stopLossRisk +
        dailyLossRisk +
        circuitBreakerRisk +
        riskRewardRisk
      ) / 6
    };
  }

  /**
   * Update risk summary
   * @param {HTMLElement} container - Summary container
   */
  updateRiskSummary(container) {
    if (!container) return;
    
    // Calculate risk metrics
    const riskMetrics = this.calculateRiskMetrics();
    
    // Clear container
    container.innerHTML = '';
    
    // Overall risk score
    const overallRisk = document.createElement('div');
    overallRisk.className = 'text-center mb-3';
    
    const riskLabel = document.createElement('div');
    riskLabel.className = 'text-muted mb-1';
    riskLabel.textContent = 'Overall Risk Score';
    
    const riskScore = document.createElement('div');
    riskScore.className = 'h3';
    
    // Determine risk level
    let riskLevel, riskClass;
    if (riskMetrics.overallRisk < 30) {
      riskLevel = 'Conservative';
      riskClass = 'text-success';
    } else if (riskMetrics.overallRisk < 60) {
      riskLevel = 'Moderate';
      riskClass = 'text-warning';
    } else {
      riskLevel = 'Aggressive';
      riskClass = 'text-danger';
    }
    
    riskScore.className = `h3 ${riskClass}`;
    riskScore.textContent = `${Math.round(riskMetrics.overallRisk)} - ${riskLevel}`;
    
    overallRisk.appendChild(riskLabel);
    overallRisk.appendChild(riskScore);
    container.appendChild(overallRisk);
    
    // Risk level description
    const riskDescription = document.createElement('div');
    riskDescription.className = 'small';
    
    let description;
    if (riskMetrics.overallRisk < 30) {
      description = 'This conservative risk profile prioritizes capital preservation with strict position sizing and risk controls. Suitable for risk-averse investors.';
    } else if (riskMetrics.overallRisk < 60) {
      description = 'This moderate risk profile balances growth opportunities with reasonable risk controls. Suitable for balanced investors seeking growth with protection.';
    } else {
      description = 'This aggressive risk profile maximizes growth potential with higher risk tolerance. Suitable for risk-tolerant investors seeking maximum returns.';
    }
    
    riskDescription.textContent = description;
    container.appendChild(riskDescription);
  }

  /**
   * Update risk visualization with current data
   */
  updateRiskVisualization() {
    if (!this.riskRadarChart) return;
    
    const container = document.getElementById('risk-visualization-container');
    if (!container) return;
    
    // Update risk summary
    const summaryContainer = document.getElementById('risk-summary-container');
    if (summaryContainer) {
      this.updateRiskSummary(summaryContainer);
    }
    
    // Calculate risk metrics
    const riskMetrics = this.calculateRiskMetrics();
    
    // Update chart data
    if (this.riskRadarChart.chartInstance) {
      this.riskRadarChart.chartInstance.data.datasets[0].data = [
        riskMetrics.positionSizeRisk,
        riskMetrics.sectorExposureRisk,
        riskMetrics.stopLossRisk,
        riskMetrics.dailyLossRisk,
        riskMetrics.circuitBreakerRisk,
        riskMetrics.riskRewardRisk
      ];
      
      this.riskRadarChart.chartInstance.update();
    }
  }
}

export default RiskConfigPanel;
