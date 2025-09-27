/**
 * Orders Management Interface Component
 * 
 * Displays active and historical orders with filtering options,
 * order creation/modification capabilities, and execution metrics
 */

import apiService from '../services/api.service.js';
import websocketService from '../services/websocket.service.js';
import Card from './Card.js';
import DataTable from './DataTable.js';
import OrderForm from './OrderForm.js';

class OrdersManagementInterface {
  /**
   * Create a new OrdersManagementInterface component
   * @param {Object} options - Interface options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onOrderClick - Order click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onOrderClick = options.onOrderClick;
    
    this.orders = [];
    this.container = null;
    this.ordersTable = null;
    this.orderForm = null;
    this.selectedOrder = null;
    
    this.isLoading = true;
    this.showForm = false;
    this.formMode = 'create'; // 'create' or 'edit'
    
    this.filters = {
      status: 'active',
      side: 'all',
      type: 'all',
      dateRange: '7d'
    };
  }

  /**
   * Initialize interface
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
    await this.loadOrders();
    
    // Set up WebSocket for real-time updates
    this.setupWebSocket();
  }

  /**
   * Render interface structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Orders table (left/full width when form is hidden)
    const ordersTableContainer = document.createElement('div');
    ordersTableContainer.className = this.showForm ? 'col-span-8' : 'col-span-12';
    ordersTableContainer.id = 'orders-table-container';
    dashboardGrid.appendChild(ordersTableContainer);
    
    // Order form (right, only when visible)
    if (this.showForm) {
      const orderFormContainer = document.createElement('div');
      orderFormContainer.className = 'col-span-4';
      orderFormContainer.id = 'order-form-container';
      dashboardGrid.appendChild(orderFormContainer);
    }
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderOrdersTable();
    
    if (this.showForm) {
      this.renderOrderForm();
    }
  }

  /**
   * Load orders data from API
   */
  async loadOrders() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      // Build query parameters based on filters
      const params = {};
      
      if (this.filters.status !== 'all') {
        params.status = this.filters.status;
      }
      
      if (this.filters.side !== 'all') {
        params.side = this.filters.side;
      }
      
      if (this.filters.type !== 'all') {
        params.type = this.filters.type;
      }
      
      if (this.filters.dateRange !== 'all') {
        params.date_range = this.filters.dateRange;
      }
      
      const response = await apiService.get('/api/v1/orders/', params);
      this.orders = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading orders:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Set up WebSocket for real-time order updates
   */
  setupWebSocket() {
    websocketService.connect();
    
    // Subscribe to orders channel
    websocketService.subscribe('orders');
    
    // Listen for order updates
    websocketService.addEventListener('orders', (data) => {
      if (data.action === 'update') {
        this.updateOrder(data.order);
      } else if (data.action === 'new') {
        this.addOrder(data.order);
      } else if (data.action === 'delete') {
        this.removeOrder(data.orderId);
      }
    });
  }

  /**
   * Update an order
   * @param {Object} updatedOrder - Updated order data
   */
  updateOrder(updatedOrder) {
    const index = this.orders.findIndex(o => o.id === updatedOrder.id);
    
    if (index !== -1) {
      this.orders[index] = updatedOrder;
      
      // If this is the selected order, update the form
      if (this.selectedOrder && this.selectedOrder.id === updatedOrder.id) {
        this.selectedOrder = updatedOrder;
        
        if (this.showForm) {
          this.updateOrderForm();
        }
      }
      
      this.updateOrdersTable();
    }
  }

  /**
   * Add a new order
   * @param {Object} newOrder - New order data
   */
  addOrder(newOrder) {
    this.orders.unshift(newOrder);
    this.updateOrdersTable();
  }

  /**
   * Remove an order
   * @param {string} orderId - Order ID to remove
   */
  removeOrder(orderId) {
    this.orders = this.orders.filter(o => o.id !== orderId);
    
    // If this is the selected order, close the form
    if (this.selectedOrder && this.selectedOrder.id === orderId) {
      this.closeOrderForm();
    }
    
    this.updateOrdersTable();
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateOrdersTable();
    
    if (this.showForm) {
      this.updateOrderForm();
    }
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
   * Format date value
   * @param {string} dateString - ISO date string
   * @returns {string} - Formatted date string
   */
  formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    }).format(date);
  }

  /**
   * Create a new order
   * @param {Object} orderData - Order data
   */
  async createOrder(orderData) {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.post('/api/v1/orders/', orderData);
      const newOrder = response.data;
      
      // Add to orders list
      this.addOrder(newOrder);
      
      this.isLoading = false;
      this.closeOrderForm();
      
      // Show success message
      this.showMessage('Order created successfully', 'success');
    } catch (error) {
      console.error('Error creating order:', error);
      this.isLoading = false;
      this.updateLoadingState();
      
      // Show error message
      this.showMessage('Error creating order: ' + (error.message || 'Unknown error'), 'danger');
    }
  }

  /**
   * Update an existing order
   * @param {string} orderId - Order ID to update
   * @param {Object} orderData - Updated order data
   */
  async updateOrderData(orderId, orderData) {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.put(`/api/v1/orders/${orderId}`, orderData);
      const updatedOrder = response.data;
      
      // Update in orders list
      this.updateOrder(updatedOrder);
      
      this.isLoading = false;
      this.closeOrderForm();
      
      // Show success message
      this.showMessage('Order updated successfully', 'success');
    } catch (error) {
      console.error('Error updating order:', error);
      this.isLoading = false;
      this.updateLoadingState();
      
      // Show error message
      this.showMessage('Error updating order: ' + (error.message || 'Unknown error'), 'danger');
    }
  }

  /**
   * Cancel an order
   * @param {string} orderId - Order ID to cancel
   */
  async cancelOrder(orderId) {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      await apiService.delete(`/api/v1/orders/${orderId}`);
      
      // Remove from orders list
      this.removeOrder(orderId);
      
      this.isLoading = false;
      this.updateLoadingState();
      
      // Show success message
      this.showMessage('Order cancelled successfully', 'success');
    } catch (error) {
      console.error('Error cancelling order:', error);
      this.isLoading = false;
      this.updateLoadingState();
      
      // Show error message
      this.showMessage('Error cancelling order: ' + (error.message || 'Unknown error'), 'danger');
    }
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
   * Open order form for creating a new order
   */
  openCreateOrderForm() {
    this.formMode = 'create';
    this.selectedOrder = null;
    this.showForm = true;
    this.renderStructure();
  }

  /**
   * Open order form for editing an existing order
   * @param {Object} order - Order to edit
   */
  openEditOrderForm(order) {
    this.formMode = 'edit';
    this.selectedOrder = order;
    this.showForm = true;
    this.renderStructure();
  }

  /**
   * Close order form
   */
  closeOrderForm() {
    this.showForm = false;
    this.selectedOrder = null;
    this.renderStructure();
  }

  /**
   * Render orders table
   */
  renderOrdersTable() {
    const container = document.getElementById('orders-table-container');
    if (!container) return;
    
    // Create filter controls
    const filterControls = document.createElement('div');
    filterControls.className = 'row g-3 mb-3';
    
    // Status filter
    const statusCol = document.createElement('div');
    statusCol.className = 'col-md-3';
    
    const statusGroup = document.createElement('div');
    statusGroup.className = 'form-group';
    
    const statusLabel = document.createElement('label');
    statusLabel.className = 'form-label';
    statusLabel.textContent = 'Status';
    
    const statusSelect = document.createElement('select');
    statusSelect.className = 'form-select';
    
    const statusOptions = [
      { value: 'active', label: 'Active Orders' },
      { value: 'filled', label: 'Filled Orders' },
      { value: 'cancelled', label: 'Cancelled Orders' },
      { value: 'rejected', label: 'Rejected Orders' },
      { value: 'all', label: 'All Orders' }
    ];
    
    statusOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.status === option.value;
      statusSelect.appendChild(optionElement);
    });
    
    statusSelect.addEventListener('change', (e) => {
      this.filters.status = e.target.value;
      this.loadOrders();
    });
    
    statusGroup.appendChild(statusLabel);
    statusGroup.appendChild(statusSelect);
    statusCol.appendChild(statusGroup);
    filterControls.appendChild(statusCol);
    
    // Side filter
    const sideCol = document.createElement('div');
    sideCol.className = 'col-md-2';
    
    const sideGroup = document.createElement('div');
    sideGroup.className = 'form-group';
    
    const sideLabel = document.createElement('label');
    sideLabel.className = 'form-label';
    sideLabel.textContent = 'Side';
    
    const sideSelect = document.createElement('select');
    sideSelect.className = 'form-select';
    
    const sideOptions = [
      { value: 'all', label: 'All' },
      { value: 'buy', label: 'Buy' },
      { value: 'sell', label: 'Sell' }
    ];
    
    sideOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.side === option.value;
      sideSelect.appendChild(optionElement);
    });
    
    sideSelect.addEventListener('change', (e) => {
      this.filters.side = e.target.value;
      this.loadOrders();
    });
    
    sideGroup.appendChild(sideLabel);
    sideGroup.appendChild(sideSelect);
    sideCol.appendChild(sideGroup);
    filterControls.appendChild(sideCol);
    
    // Type filter
    const typeCol = document.createElement('div');
    typeCol.className = 'col-md-2';
    
    const typeGroup = document.createElement('div');
    typeGroup.className = 'form-group';
    
    const typeLabel = document.createElement('label');
    typeLabel.className = 'form-label';
    typeLabel.textContent = 'Type';
    
    const typeSelect = document.createElement('select');
    typeSelect.className = 'form-select';
    
    const typeOptions = [
      { value: 'all', label: 'All' },
      { value: 'market', label: 'Market' },
      { value: 'limit', label: 'Limit' },
      { value: 'stop', label: 'Stop' },
      { value: 'stop_limit', label: 'Stop Limit' }
    ];
    
    typeOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.type === option.value;
      typeSelect.appendChild(optionElement);
    });
    
    typeSelect.addEventListener('change', (e) => {
      this.filters.type = e.target.value;
      this.loadOrders();
    });
    
    typeGroup.appendChild(typeLabel);
    typeGroup.appendChild(typeSelect);
    typeCol.appendChild(typeGroup);
    filterControls.appendChild(typeCol);
    
    // Date range filter
    const dateRangeCol = document.createElement('div');
    dateRangeCol.className = 'col-md-2';
    
    const dateRangeGroup = document.createElement('div');
    dateRangeGroup.className = 'form-group';
    
    const dateRangeLabel = document.createElement('label');
    dateRangeLabel.className = 'form-label';
    dateRangeLabel.textContent = 'Date Range';
    
    const dateRangeSelect = document.createElement('select');
    dateRangeSelect.className = 'form-select';
    
    const dateRangeOptions = [
      { value: '1d', label: 'Today' },
      { value: '7d', label: 'Last 7 Days' },
      { value: '30d', label: 'Last 30 Days' },
      { value: '90d', label: 'Last 90 Days' },
      { value: 'all', label: 'All Time' }
    ];
    
    dateRangeOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.dateRange === option.value;
      dateRangeSelect.appendChild(optionElement);
    });
    
    dateRangeSelect.addEventListener('change', (e) => {
      this.filters.dateRange = e.target.value;
      this.loadOrders();
    });
    
    dateRangeGroup.appendChild(dateRangeLabel);
    dateRangeGroup.appendChild(dateRangeSelect);
    dateRangeCol.appendChild(dateRangeGroup);
    filterControls.appendChild(dateRangeCol);
    
    // Create order button
    const buttonCol = document.createElement('div');
    buttonCol.className = 'col-md-3 d-flex align-items-end';
    
    const createButton = document.createElement('button');
    createButton.type = 'button';
    createButton.className = 'btn btn-primary';
    createButton.innerHTML = '<i class="bi bi-plus-circle"></i> New Order';
    createButton.addEventListener('click', () => {
      this.openCreateOrderForm();
    });
    
    buttonCol.appendChild(createButton);
    filterControls.appendChild(buttonCol);
    
    // Define columns
    const columns = [
      {
        key: 'created_at',
        label: 'Created',
        sortable: true,
        formatter: (value) => this.formatDate(value)
      },
      {
        key: 'symbol',
        label: 'Symbol',
        sortable: true
      },
      {
        key: 'side',
        label: 'Side',
        sortable: true,
        formatter: (value) => {
          const className = value.toLowerCase() === 'buy' ? 'text-success' : 'text-danger';
          return `<span class="${className}">${value.toUpperCase()}</span>`;
        }
      },
      {
        key: 'type',
        label: 'Type',
        sortable: true,
        formatter: (value) => value.replace('_', ' ').toUpperCase()
      },
      {
        key: 'quantity',
        label: 'Quantity',
        sortable: true,
        formatter: (value) => value.toLocaleString()
      },
      {
        key: 'price',
        label: 'Price',
        sortable: true,
        formatter: (value, row) => {
          if (row.type.toLowerCase() === 'market') {
            return 'Market';
          }
          return this.formatCurrency(value);
        }
      },
      {
        key: 'status',
        label: 'Status',
        sortable: true,
        formatter: (value) => {
          let badgeClass = 'bg-secondary';
          
          switch (value.toLowerCase()) {
            case 'new':
            case 'pending':
              badgeClass = 'bg-primary';
              break;
            case 'filled':
              badgeClass = 'bg-success';
              break;
            case 'partially_filled':
              badgeClass = 'bg-info';
              break;
            case 'cancelled':
              badgeClass = 'bg-warning';
              break;
            case 'rejected':
              badgeClass = 'bg-danger';
              break;
          }
          
          return `<span class="badge ${badgeClass}">${value.replace('_', ' ')}</span>`;
        }
      },
      {
        key: 'filled_quantity',
        label: 'Filled',
        sortable: true,
        formatter: (value, row) => {
          if (row.status.toLowerCase() === 'filled') {
            return row.quantity.toLocaleString();
          }
          return value.toLocaleString();
        }
      },
      {
        key: 'actions',
        label: 'Actions',
        sortable: false,
        formatter: (value, row) => {
          const isActive = ['new', 'pending', 'partially_filled'].includes(row.status.toLowerCase());
          
          if (isActive) {
            return `
              <div class="btn-group btn-group-sm">
                <button class="btn btn-outline-primary edit-order" data-id="${row.id}">
                  <i class="bi bi-pencil"></i>
                </button>
                <button class="btn btn-outline-danger cancel-order" data-id="${row.id}">
                  <i class="bi bi-x-circle"></i>
                </button>
              </div>
            `;
          }
          
          return `
            <div class="btn-group btn-group-sm">
              <button class="btn btn-outline-secondary view-order" data-id="${row.id}">
                <i class="bi bi-eye"></i>
              </button>
            </div>
          `;
        }
      }
    ];
    
    // Create content with filters and table
    const content = document.createElement('div');
    content.appendChild(filterControls);
    
    // Create card with table
    const card = new Card({
      title: 'Orders Management',
      subtitle: `${this.orders.length} orders`,
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadOrders().then(callback);
      }
    });
    
    // Create table
    this.ordersTable = new DataTable({
      columns,
      data: this.orders,
      sortable: true,
      filterable: true,
      pageable: true,
      pageSize: 10,
      onRowClick: (row) => {
        if (this.onOrderClick) {
          this.onOrderClick(row);
        }
      }
    });
    
    content.appendChild(this.ordersTable.render());
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
    
    // Add event listeners for action buttons
    const editButtons = container.querySelectorAll('.edit-order');
    editButtons.forEach(button => {
      button.addEventListener('click', (e) => {
        e.stopPropagation();
        const orderId = button.dataset.id;
        const order = this.orders.find(o => o.id === orderId);
        if (order) {
          this.openEditOrderForm(order);
        }
      });
    });
    
    const cancelButtons = container.querySelectorAll('.cancel-order');
    cancelButtons.forEach(button => {
      button.addEventListener('click', (e) => {
        e.stopPropagation();
        const orderId = button.dataset.id;
        if (confirm('Are you sure you want to cancel this order?')) {
          this.cancelOrder(orderId);
        }
      });
    });
    
    const viewButtons = container.querySelectorAll('.view-order');
    viewButtons.forEach(button => {
      button.addEventListener('click', (e) => {
        e.stopPropagation();
        const orderId = button.dataset.id;
        const order = this.orders.find(o => o.id === orderId);
        if (order) {
          this.openEditOrderForm(order);
        }
      });
    });
  }

  /**
   * Update orders table with current data
   */
  updateOrdersTable() {
    const container = document.getElementById('orders-table-container');
    if (!container) return;
    
    this.renderOrdersTable();
  }

  /**
   * Render order form
   */
  renderOrderForm() {
    const container = document.getElementById('order-form-container');
    if (!container) return;
    
    // Create form
    const formContainer = document.createElement('div');
    
    // Create card with form
    const card = new Card({
      title: this.formMode === 'create' ? 'Create Order' : 'Edit Order',
      subtitle: this.selectedOrder ? `Order ID: ${this.selectedOrder.id}` : '',
      loading: this.isLoading,
      onClose: () => {
        this.closeOrderForm();
      }
    });
    
    // Create order form
    this.orderForm = new OrderForm({
      mode: this.formMode,
      order: this.selectedOrder,
      onSubmit: (orderData) => {
        if (this.formMode === 'create') {
          this.createOrder(orderData);
        } else {
          this.updateOrderData(this.selectedOrder.id, orderData);
        }
      },
      onCancel: () => {
        this.closeOrderForm();
      }
    });
    
    formContainer.appendChild(this.orderForm.render());
    
    container.innerHTML = '';
    container.appendChild(card.render(formContainer));
  }

  /**
   * Update order form with current data
   */
  updateOrderForm() {
    const container = document.getElementById('order-form-container');
    if (!container) return;
    
    this.renderOrderForm();
  }
}

export default OrdersManagementInterface;
