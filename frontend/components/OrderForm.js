/**
 * Order Form Component
 * 
 * Form for creating and editing orders with validation,
 * dynamic fields based on order type, and risk analysis
 */

import apiService from '../services/api.service.js';

class OrderForm {
  /**
   * Create a new OrderForm component
   * @param {Object} options - Form options
   * @param {string} options.mode - Form mode ('create' or 'edit')
   * @param {Object} options.order - Order data for edit mode (optional)
   * @param {Function} options.onSubmit - Submit callback
   * @param {Function} options.onCancel - Cancel callback
   */
  constructor(options = {}) {
    this.mode = options.mode || 'create';
    this.order = options.order || null;
    this.onSubmit = options.onSubmit;
    this.onCancel = options.onCancel;
    
    this.accounts = [];
    this.symbols = [];
    this.isLoading = true;
    this.formData = this.initFormData();
    this.validationErrors = {};
    this.riskAnalysis = null;
  }

  /**
   * Initialize form data
   * @returns {Object} - Initial form data
   */
  initFormData() {
    // Default values for new order
    const defaults = {
      account_id: '',
      symbol: '',
      side: 'buy',
      type: 'market',
      quantity: '',
      price: '',
      stop_price: '',
      time_in_force: 'day',
      extended_hours: false,
      client_order_id: this.generateClientOrderId()
    };
    
    // Use order data if in edit mode
    if (this.mode === 'edit' && this.order) {
      return {
        ...defaults,
        ...this.order
      };
    }
    
    return defaults;
  }

  /**
   * Generate a unique client order ID
   * @returns {string} - Client order ID
   */
  generateClientOrderId() {
    const timestamp = new Date().getTime();
    const random = Math.floor(Math.random() * 1000);
    return `order-${timestamp}-${random}`;
  }

  /**
   * Render the form
   * @returns {HTMLElement} - Form element
   */
  async render() {
    const form = document.createElement('form');
    form.id = 'order-form';
    form.className = 'needs-validation';
    form.noValidate = true;
    
    // Load accounts and symbols if in create mode
    if (this.mode === 'create') {
      await this.loadAccounts();
      await this.loadSymbols();
    }
    
    // Account selection (create mode only)
    if (this.mode === 'create') {
      const accountGroup = this.createFormGroup('account_id', 'Account', 'select', {
        required: true,
        options: this.accounts.map(account => ({
          value: account.id,
          label: `${account.name} (${account.broker})`
        }))
      });
      form.appendChild(accountGroup);
    }
    
    // Symbol selection
    const symbolGroup = this.createFormGroup('symbol', 'Symbol', this.mode === 'create' ? 'select' : 'text', {
      required: true,
      readOnly: this.mode === 'edit',
      options: this.symbols.map(symbol => ({
        value: symbol.symbol,
        label: `${symbol.symbol} - ${symbol.company_name}`
      }))
    });
    form.appendChild(symbolGroup);
    
    // Side selection
    const sideGroup = this.createFormGroup('side', 'Side', 'radio', {
      required: true,
      readOnly: this.mode === 'edit',
      options: [
        { value: 'buy', label: 'Buy' },
        { value: 'sell', label: 'Sell' }
      ],
      inline: true
    });
    form.appendChild(sideGroup);
    
    // Order type selection
    const typeGroup = this.createFormGroup('type', 'Order Type', 'select', {
      required: true,
      readOnly: this.mode === 'edit',
      options: [
        { value: 'market', label: 'Market' },
        { value: 'limit', label: 'Limit' },
        { value: 'stop', label: 'Stop' },
        { value: 'stop_limit', label: 'Stop Limit' }
      ]
    });
    form.appendChild(typeGroup);
    
    // Quantity input
    const quantityGroup = this.createFormGroup('quantity', 'Quantity', 'number', {
      required: true,
      min: 1,
      step: 1,
      readOnly: this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status)
    });
    form.appendChild(quantityGroup);
    
    // Price input (for limit and stop_limit orders)
    if (['limit', 'stop_limit'].includes(this.formData.type)) {
      const priceGroup = this.createFormGroup('price', 'Limit Price', 'number', {
        required: true,
        min: 0.01,
        step: 0.01,
        readOnly: this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status)
      });
      form.appendChild(priceGroup);
    }
    
    // Stop price input (for stop and stop_limit orders)
    if (['stop', 'stop_limit'].includes(this.formData.type)) {
      const stopPriceGroup = this.createFormGroup('stop_price', 'Stop Price', 'number', {
        required: true,
        min: 0.01,
        step: 0.01,
        readOnly: this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status)
      });
      form.appendChild(stopPriceGroup);
    }
    
    // Time in force selection
    const timeInForceGroup = this.createFormGroup('time_in_force', 'Time In Force', 'select', {
      required: true,
      readOnly: this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status),
      options: [
        { value: 'day', label: 'Day' },
        { value: 'gtc', label: 'Good Till Cancelled' },
        { value: 'ioc', label: 'Immediate or Cancel' },
        { value: 'fok', label: 'Fill or Kill' }
      ]
    });
    form.appendChild(timeInForceGroup);
    
    // Extended hours checkbox
    const extendedHoursGroup = this.createFormGroup('extended_hours', 'Extended Hours', 'checkbox', {
      label: 'Allow execution during extended hours',
      readOnly: this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status)
    });
    form.appendChild(extendedHoursGroup);
    
    // Risk analysis section (only if we have risk data)
    if (this.riskAnalysis) {
      const riskSection = this.createRiskAnalysisSection();
      form.appendChild(riskSection);
    }
    
    // Form buttons
    const buttonGroup = document.createElement('div');
    buttonGroup.className = 'mt-4 d-flex justify-content-between';
    
    const cancelButton = document.createElement('button');
    cancelButton.type = 'button';
    cancelButton.className = 'btn btn-outline-secondary';
    cancelButton.textContent = 'Cancel';
    cancelButton.addEventListener('click', () => {
      if (this.onCancel) {
        this.onCancel();
      }
    });
    
    const submitButton = document.createElement('button');
    submitButton.type = 'submit';
    submitButton.className = 'btn btn-primary';
    submitButton.textContent = this.mode === 'create' ? 'Create Order' : 'Update Order';
    
    // Disable submit button for completed orders
    if (this.mode === 'edit' && ['filled', 'cancelled', 'rejected'].includes(this.order?.status)) {
      submitButton.disabled = true;
    }
    
    buttonGroup.appendChild(cancelButton);
    buttonGroup.appendChild(submitButton);
    form.appendChild(buttonGroup);
    
    // Add form submit handler
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      this.handleSubmit();
    });
    
    // Add change handlers for dynamic fields
    const typeSelect = form.querySelector('#type');
    if (typeSelect) {
      typeSelect.addEventListener('change', (e) => {
        this.formData.type = e.target.value;
        // Re-render the form to update dynamic fields
        const parent = form.parentNode;
        parent.replaceChild(this.render(), form);
      });
    }
    
    // Add change handlers for risk analysis
    const symbolSelect = form.querySelector('#symbol');
    const quantityInput = form.querySelector('#quantity');
    
    if (symbolSelect) {
      symbolSelect.addEventListener('change', (e) => {
        this.formData.symbol = e.target.value;
        this.updateRiskAnalysis();
      });
    }
    
    if (quantityInput) {
      quantityInput.addEventListener('input', (e) => {
        this.formData.quantity = e.target.value;
        this.updateRiskAnalysis();
      });
    }
    
    return form;
  }

  /**
   * Create a form group
   * @param {string} id - Field ID
   * @param {string} label - Field label
   * @param {string} type - Field type
   * @param {Object} options - Field options
   * @returns {HTMLElement} - Form group element
   */
  createFormGroup(id, label, type, options = {}) {
    const formGroup = document.createElement('div');
    formGroup.className = 'mb-3';
    
    // Label (except for checkbox)
    if (type !== 'checkbox') {
      const labelElement = document.createElement('label');
      labelElement.className = 'form-label';
      labelElement.htmlFor = id;
      labelElement.textContent = label;
      formGroup.appendChild(labelElement);
    }
    
    // Input element
    let input;
    
    switch (type) {
      case 'select':
        input = document.createElement('select');
        input.className = 'form-select';
        
        // Add options
        if (options.options) {
          options.options.forEach(option => {
            const optionElement = document.createElement('option');
            optionElement.value = option.value;
            optionElement.textContent = option.label;
            optionElement.selected = this.formData[id] === option.value;
            input.appendChild(optionElement);
          });
        }
        break;
        
      case 'radio':
        input = document.createElement('div');
        input.className = options.inline ? 'd-flex gap-3' : '';
        
        // Add radio options
        if (options.options) {
          options.options.forEach(option => {
            const radioContainer = document.createElement('div');
            radioContainer.className = options.inline ? 'form-check form-check-inline' : 'form-check';
            
            const radioInput = document.createElement('input');
            radioInput.className = 'form-check-input';
            radioInput.type = 'radio';
            radioInput.name = id;
            radioInput.id = `${id}-${option.value}`;
            radioInput.value = option.value;
            radioInput.checked = this.formData[id] === option.value;
            radioInput.disabled = options.readOnly;
            
            radioInput.addEventListener('change', () => {
              this.formData[id] = option.value;
            });
            
            const radioLabel = document.createElement('label');
            radioLabel.className = 'form-check-label';
            radioLabel.htmlFor = `${id}-${option.value}`;
            radioLabel.textContent = option.label;
            
            radioContainer.appendChild(radioInput);
            radioContainer.appendChild(radioLabel);
            input.appendChild(radioContainer);
          });
        }
        break;
        
      case 'checkbox':
        const checkContainer = document.createElement('div');
        checkContainer.className = 'form-check';
        
        input = document.createElement('input');
        input.className = 'form-check-input';
        input.type = 'checkbox';
        input.checked = this.formData[id];
        input.disabled = options.readOnly;
        
        const checkLabel = document.createElement('label');
        checkLabel.className = 'form-check-label';
        checkLabel.htmlFor = id;
        checkLabel.textContent = options.label || label;
        
        checkContainer.appendChild(input);
        checkContainer.appendChild(checkLabel);
        formGroup.appendChild(checkContainer);
        break;
        
      default:
        input = document.createElement('input');
        input.className = 'form-control';
        input.type = type;
        input.value = this.formData[id] || '';
        
        // Add attributes
        if (options.min !== undefined) input.min = options.min;
        if (options.max !== undefined) input.max = options.max;
        if (options.step !== undefined) input.step = options.step;
        if (options.readOnly) input.readOnly = true;
        break;
    }
    
    // Common attributes
    if (type !== 'checkbox') {
      input.id = id;
      input.name = id;
      input.required = options.required;
      
      // Add change handler
      input.addEventListener('change', (e) => {
        if (type === 'checkbox') {
          this.formData[id] = e.target.checked;
        } else {
          this.formData[id] = e.target.value;
        }
        
        // Validate field
        this.validateField(id);
      });
      
      formGroup.appendChild(input);
    }
    
    // Add validation feedback
    if (this.validationErrors[id]) {
      const feedback = document.createElement('div');
      feedback.className = 'invalid-feedback';
      feedback.textContent = this.validationErrors[id];
      formGroup.appendChild(feedback);
      
      // Add invalid class to input
      if (input.classList) {
        input.classList.add('is-invalid');
      }
    }
    
    return formGroup;
  }

  /**
   * Create risk analysis section
   * @returns {HTMLElement} - Risk analysis section
   */
  createRiskAnalysisSection() {
    const section = document.createElement('div');
    section.className = 'mt-4 p-3 border rounded bg-light';
    
    const title = document.createElement('h5');
    title.className = 'mb-3';
    title.textContent = 'Risk Analysis';
    section.appendChild(title);
    
    // Create risk metrics table
    const table = document.createElement('table');
    table.className = 'table table-sm';
    
    const tbody = document.createElement('tbody');
    
    // Add risk metrics
    const addMetric = (name, value, valueClass = '') => {
      const row = document.createElement('tr');
      
      const nameCell = document.createElement('td');
      nameCell.textContent = name;
      
      const valueCell = document.createElement('td');
      valueCell.className = valueClass;
      valueCell.textContent = value;
      
      row.appendChild(nameCell);
      row.appendChild(valueCell);
      tbody.appendChild(row);
    };
    
    // Format currency
    const formatCurrency = (value) => {
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      }).format(value);
    };
    
    // Format percentage
    const formatPercentage = (value) => {
      return new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      }).format(value / 100);
    };
    
    // Add metrics
    addMetric('Estimated Cost', formatCurrency(this.riskAnalysis.estimated_cost));
    addMetric('Account Impact', formatPercentage(this.riskAnalysis.account_impact));
    
    const positionSizeClass = 
      this.riskAnalysis.position_size_risk === 'low' ? 'text-success' :
      this.riskAnalysis.position_size_risk === 'medium' ? 'text-warning' :
      'text-danger';
    
    addMetric('Position Size Risk', this.riskAnalysis.position_size_risk.toUpperCase(), positionSizeClass);
    
    if (this.riskAnalysis.stop_loss_price) {
      addMetric('Recommended Stop Loss', formatCurrency(this.riskAnalysis.stop_loss_price));
    }
    
    if (this.riskAnalysis.take_profit_price) {
      addMetric('Recommended Take Profit', formatCurrency(this.riskAnalysis.take_profit_price));
    }
    
    if (this.riskAnalysis.max_loss) {
      addMetric('Maximum Loss', formatCurrency(this.riskAnalysis.max_loss));
    }
    
    if (this.riskAnalysis.risk_reward_ratio) {
      const rrClass = 
        this.riskAnalysis.risk_reward_ratio >= 2 ? 'text-success' :
        this.riskAnalysis.risk_reward_ratio >= 1 ? 'text-warning' :
        'text-danger';
      
      addMetric('Risk/Reward Ratio', this.riskAnalysis.risk_reward_ratio.toFixed(2), rrClass);
    }
    
    table.appendChild(tbody);
    section.appendChild(table);
    
    // Add risk warnings if any
    if (this.riskAnalysis.warnings && this.riskAnalysis.warnings.length > 0) {
      const warningsTitle = document.createElement('h6');
      warningsTitle.className = 'mt-3 text-danger';
      warningsTitle.textContent = 'Risk Warnings';
      section.appendChild(warningsTitle);
      
      const warningsList = document.createElement('ul');
      warningsList.className = 'text-danger small';
      
      this.riskAnalysis.warnings.forEach(warning => {
        const item = document.createElement('li');
        item.textContent = warning;
        warningsList.appendChild(item);
      });
      
      section.appendChild(warningsList);
    }
    
    return section;
  }

  /**
   * Load accounts from API
   */
  async loadAccounts() {
    try {
      const response = await apiService.get('/api/v1/accounts/');
      this.accounts = response.data || [];
      
      // Set default account if available
      if (this.accounts.length > 0 && !this.formData.account_id) {
        this.formData.account_id = this.accounts[0].id;
      }
    } catch (error) {
      console.error('Error loading accounts:', error);
    }
  }

  /**
   * Load symbols from API
   */
  async loadSymbols() {
    try {
      const response = await apiService.get('/api/v1/symbols/');
      this.symbols = response.data || [];
    } catch (error) {
      console.error('Error loading symbols:', error);
    }
  }

  /**
   * Update risk analysis based on current form data
   */
  async updateRiskAnalysis() {
    // Only update if we have symbol and quantity
    if (!this.formData.symbol || !this.formData.quantity) {
      this.riskAnalysis = null;
      return;
    }
    
    try {
      const params = {
        symbol: this.formData.symbol,
        quantity: this.formData.quantity,
        side: this.formData.side,
        account_id: this.formData.account_id
      };
      
      const response = await apiService.get('/api/v1/risk/analyze-order', params);
      this.riskAnalysis = response.data;
      
      // Re-render the form to update risk analysis section
      const form = document.getElementById('order-form');
      if (form) {
        const parent = form.parentNode;
        parent.replaceChild(this.render(), form);
      }
    } catch (error) {
      console.error('Error updating risk analysis:', error);
    }
  }

  /**
   * Validate a field
   * @param {string} fieldId - Field ID to validate
   * @returns {boolean} - Whether the field is valid
   */
  validateField(fieldId) {
    const value = this.formData[fieldId];
    
    // Clear previous error
    delete this.validationErrors[fieldId];
    
    switch (fieldId) {
      case 'account_id':
        if (!value) {
          this.validationErrors[fieldId] = 'Please select an account';
          return false;
        }
        break;
        
      case 'symbol':
        if (!value) {
          this.validationErrors[fieldId] = 'Please select a symbol';
          return false;
        }
        break;
        
      case 'quantity':
        if (!value || isNaN(value) || parseInt(value) <= 0) {
          this.validationErrors[fieldId] = 'Please enter a valid quantity';
          return false;
        }
        break;
        
      case 'price':
        if (['limit', 'stop_limit'].includes(this.formData.type)) {
          if (!value || isNaN(value) || parseFloat(value) <= 0) {
            this.validationErrors[fieldId] = 'Please enter a valid price';
            return false;
          }
        }
        break;
        
      case 'stop_price':
        if (['stop', 'stop_limit'].includes(this.formData.type)) {
          if (!value || isNaN(value) || parseFloat(value) <= 0) {
            this.validationErrors[fieldId] = 'Please enter a valid stop price';
            return false;
          }
        }
        break;
    }
    
    return true;
  }

  /**
   * Validate all fields
   * @returns {boolean} - Whether all fields are valid
   */
  validateForm() {
    let isValid = true;
    
    // Required fields for all order types
    ['account_id', 'symbol', 'quantity'].forEach(field => {
      if (!this.validateField(field)) {
        isValid = false;
      }
    });
    
    // Fields required based on order type
    if (['limit', 'stop_limit'].includes(this.formData.type)) {
      if (!this.validateField('price')) {
        isValid = false;
      }
    }
    
    if (['stop', 'stop_limit'].includes(this.formData.type)) {
      if (!this.validateField('stop_price')) {
        isValid = false;
      }
    }
    
    return isValid;
  }

  /**
   * Handle form submission
   */
  handleSubmit() {
    // Validate form
    if (!this.validateForm()) {
      // Re-render form to show validation errors
      const form = document.getElementById('order-form');
      if (form) {
        const parent = form.parentNode;
        parent.replaceChild(this.render(), form);
      }
      return;
    }
    
    // Prepare order data
    const orderData = { ...this.formData };
    
    // Convert numeric fields
    orderData.quantity = parseInt(orderData.quantity);
    
    if (orderData.price) {
      orderData.price = parseFloat(orderData.price);
    }
    
    if (orderData.stop_price) {
      orderData.stop_price = parseFloat(orderData.stop_price);
    }
    
    // Remove fields not needed based on order type
    if (orderData.type === 'market') {
      delete orderData.price;
      delete orderData.stop_price;
    } else if (orderData.type === 'limit') {
      delete orderData.stop_price;
    } else if (orderData.type === 'stop') {
      delete orderData.price;
    }
    
    // Call submit callback
    if (this.onSubmit) {
      this.onSubmit(orderData);
    }
  }
}

export default OrderForm;
