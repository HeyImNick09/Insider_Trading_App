/**
 * Accounts Overview Component
 * 
 * Displays account information with visual indicators for buying power,
 * margin utilization, and account balance history
 */

import apiService from '../services/api.service.js';
import websocketService from '../services/websocket.service.js';
import Card from './Card.js';
import Chart from './Chart.js';
import DataTable from './DataTable.js';

class AccountsOverview {
  /**
   * Create a new AccountsOverview component
   * @param {Object} options - Overview options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onAccountClick - Account click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onAccountClick = options.onAccountClick;
    
    this.accounts = [];
    this.selectedAccount = null;
    this.accountHistory = [];
    this.container = null;
    this.accountsTable = null;
    this.balanceChart = null;
    
    this.isLoading = true;
    this.timeframe = '1m';
  }

  /**
   * Initialize overview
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
    await this.loadAccounts();
    
    // Set up WebSocket for real-time updates
    this.setupWebSocket();
  }

  /**
   * Render overview structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Account summary cards (top)
    const summaryContainer = document.createElement('div');
    summaryContainer.className = 'col-span-12';
    summaryContainer.id = 'accounts-summary-container';
    dashboardGrid.appendChild(summaryContainer);
    
    // Accounts table (left)
    const accountsTableContainer = document.createElement('div');
    accountsTableContainer.className = 'col-span-6';
    accountsTableContainer.id = 'accounts-table-container';
    dashboardGrid.appendChild(accountsTableContainer);
    
    // Account details (right)
    const accountDetailsContainer = document.createElement('div');
    accountDetailsContainer.className = 'col-span-6';
    accountDetailsContainer.id = 'account-details-container';
    dashboardGrid.appendChild(accountDetailsContainer);
    
    // Balance history chart (bottom)
    const balanceChartContainer = document.createElement('div');
    balanceChartContainer.className = 'col-span-12';
    balanceChartContainer.id = 'balance-chart-container';
    dashboardGrid.appendChild(balanceChartContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderSummaryCards();
    this.renderAccountsTable();
    this.renderAccountDetails();
    this.renderBalanceChart();
  }

  /**
   * Load accounts data from API
   */
  async loadAccounts() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const response = await apiService.get('/api/v1/accounts/');
      this.accounts = response.data || [];
      
      // Select first account by default if none selected
      if (!this.selectedAccount && this.accounts.length > 0) {
        this.selectedAccount = this.accounts[0].id;
      }
      
      this.isLoading = false;
      this.updateComponents();
      
      // Load account history for selected account
      if (this.selectedAccount) {
        await this.loadAccountHistory(this.selectedAccount);
      }
    } catch (error) {
      console.error('Error loading accounts:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Load account history data
   * @param {string} accountId - Account ID to load history for
   */
  async loadAccountHistory(accountId) {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      const params = {
        account_id: accountId,
        timeframe: this.timeframe
      };
      
      const response = await apiService.get('/api/v1/accounts/history/', params);
      this.accountHistory = response.data || [];
      
      this.isLoading = false;
      this.updateBalanceChart();
    } catch (error) {
      console.error('Error loading account history:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Set up WebSocket for real-time account updates
   */
  setupWebSocket() {
    websocketService.connect();
    
    // Subscribe to accounts channel
    websocketService.subscribe('accounts');
    
    // Listen for account updates
    websocketService.addEventListener('accounts', (data) => {
      if (data.action === 'update') {
        this.updateAccount(data.account);
      }
    });
  }

  /**
   * Update an account
   * @param {Object} updatedAccount - Updated account data
   */
  updateAccount(updatedAccount) {
    const index = this.accounts.findIndex(a => a.id === updatedAccount.id);
    
    if (index !== -1) {
      this.accounts[index] = updatedAccount;
      this.updateComponents();
    }
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateSummaryCards();
    this.updateAccountsTable();
    this.updateAccountDetails();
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
   * Calculate total account metrics
   * @returns {Object} - Total metrics
   */
  calculateTotals() {
    const totals = {
      balance: 0,
      equity: 0,
      buyingPower: 0,
      marginUsed: 0,
      marginUtilization: 0
    };
    
    this.accounts.forEach(account => {
      totals.balance += account.balance;
      totals.equity += account.equity;
      totals.buyingPower += account.buying_power;
      totals.marginUsed += account.margin_used;
    });
    
    // Calculate margin utilization
    if (totals.equity > 0) {
      totals.marginUtilization = (totals.marginUsed / totals.equity) * 100;
    }
    
    return totals;
  }

  /**
   * Render summary cards
   */
  renderSummaryCards() {
    const container = document.getElementById('accounts-summary-container');
    if (!container) return;
    
    const totals = this.calculateTotals();
    
    // Create summary cards grid
    const summaryGrid = document.createElement('div');
    summaryGrid.className = 'row g-3';
    
    // Total balance card
    const balanceCol = document.createElement('div');
    balanceCol.className = 'col-md-3';
    
    const balanceCard = document.createElement('div');
    balanceCard.className = 'stats-card';
    
    const balanceTitle = document.createElement('div');
    balanceTitle.className = 'stats-card-title';
    balanceTitle.textContent = 'Total Balance';
    
    const balanceValue = document.createElement('div');
    balanceValue.className = 'stats-card-value';
    balanceValue.textContent = this.formatCurrency(totals.balance);
    
    balanceCard.appendChild(balanceTitle);
    balanceCard.appendChild(balanceValue);
    balanceCol.appendChild(balanceCard);
    summaryGrid.appendChild(balanceCol);
    
    // Total equity card
    const equityCol = document.createElement('div');
    equityCol.className = 'col-md-3';
    
    const equityCard = document.createElement('div');
    equityCard.className = 'stats-card';
    
    const equityTitle = document.createElement('div');
    equityTitle.className = 'stats-card-title';
    equityTitle.textContent = 'Total Equity';
    
    const equityValue = document.createElement('div');
    equityValue.className = 'stats-card-value';
    equityValue.textContent = this.formatCurrency(totals.equity);
    
    equityCard.appendChild(equityTitle);
    equityCard.appendChild(equityValue);
    equityCol.appendChild(equityCard);
    summaryGrid.appendChild(equityCol);
    
    // Buying power card
    const buyingPowerCol = document.createElement('div');
    buyingPowerCol.className = 'col-md-3';
    
    const buyingPowerCard = document.createElement('div');
    buyingPowerCard.className = 'stats-card';
    
    const buyingPowerTitle = document.createElement('div');
    buyingPowerTitle.className = 'stats-card-title';
    buyingPowerTitle.textContent = 'Buying Power';
    
    const buyingPowerValue = document.createElement('div');
    buyingPowerValue.className = 'stats-card-value';
    buyingPowerValue.textContent = this.formatCurrency(totals.buyingPower);
    
    buyingPowerCard.appendChild(buyingPowerTitle);
    buyingPowerCard.appendChild(buyingPowerValue);
    buyingPowerCol.appendChild(buyingPowerCard);
    summaryGrid.appendChild(buyingPowerCol);
    
    // Margin utilization card
    const marginCol = document.createElement('div');
    marginCol.className = 'col-md-3';
    
    const marginCard = document.createElement('div');
    marginCard.className = 'stats-card';
    
    const marginTitle = document.createElement('div');
    marginTitle.className = 'stats-card-title';
    marginTitle.textContent = 'Margin Utilization';
    
    const marginValue = document.createElement('div');
    marginValue.className = 'stats-card-value';
    marginValue.textContent = this.formatPercentage(totals.marginUtilization);
    
    // Add progress bar for margin utilization
    const marginProgress = document.createElement('div');
    marginProgress.className = 'progress mt-2';
    marginProgress.style.height = '6px';
    
    const marginBar = document.createElement('div');
    marginBar.className = 'progress-bar';
    marginBar.style.width = `${totals.marginUtilization}%`;
    
    // Set color based on utilization
    if (totals.marginUtilization < 25) {
      marginBar.classList.add('bg-success');
    } else if (totals.marginUtilization < 50) {
      marginBar.classList.add('bg-info');
    } else if (totals.marginUtilization < 75) {
      marginBar.classList.add('bg-warning');
    } else {
      marginBar.classList.add('bg-danger');
    }
    
    marginProgress.appendChild(marginBar);
    
    marginCard.appendChild(marginTitle);
    marginCard.appendChild(marginValue);
    marginCard.appendChild(marginProgress);
    marginCol.appendChild(marginCard);
    summaryGrid.appendChild(marginCol);
    
    // Create card with summary grid
    const card = new Card({
      title: 'Accounts Summary',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadAccounts().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(summaryGrid));
  }

  /**
   * Update summary cards with current data
   */
  updateSummaryCards() {
    const container = document.getElementById('accounts-summary-container');
    if (!container) return;
    
    this.renderSummaryCards();
  }

  /**
   * Render accounts table
   */
  renderAccountsTable() {
    const container = document.getElementById('accounts-table-container');
    if (!container) return;
    
    // Define columns
    const columns = [
      {
        key: 'name',
        label: 'Account',
        sortable: true
      },
      {
        key: 'broker',
        label: 'Broker',
        sortable: true
      },
      {
        key: 'type',
        label: 'Type',
        sortable: true
      },
      {
        key: 'balance',
        label: 'Balance',
        sortable: true,
        formatter: (value) => this.formatCurrency(value)
      },
      {
        key: 'status',
        label: 'Status',
        sortable: true,
        formatter: (value) => {
          let badgeClass = 'bg-secondary';
          
          switch (value.toLowerCase()) {
            case 'active':
              badgeClass = 'bg-success';
              break;
            case 'restricted':
              badgeClass = 'bg-warning';
              break;
            case 'disabled':
              badgeClass = 'bg-danger';
              break;
          }
          
          return `<span class="badge ${badgeClass}">${value}</span>`;
        }
      }
    ];
    
    // Create card with table
    const card = new Card({
      title: 'Accounts',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadAccounts().then(callback);
      }
    });
    
    // Create table
    this.accountsTable = new DataTable({
      columns,
      data: this.accounts,
      sortable: true,
      filterable: true,
      pageable: false,
      onRowClick: (row) => {
        this.selectedAccount = row.id;
        this.loadAccountHistory(row.id);
        this.updateAccountDetails();
        
        if (this.onAccountClick) {
          this.onAccountClick(row.id);
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(this.accountsTable.render()));
    
    // Highlight selected account
    if (this.selectedAccount) {
      const rows = container.querySelectorAll('tbody tr');
      rows.forEach(row => {
        const rowData = this.accounts.find(a => a.id === this.selectedAccount);
        if (rowData && row.querySelector('td').textContent === rowData.name) {
          row.classList.add('table-active');
        }
      });
    }
  }

  /**
   * Update accounts table with current data
   */
  updateAccountsTable() {
    const container = document.getElementById('accounts-table-container');
    if (!container) return;
    
    this.renderAccountsTable();
  }

  /**
   * Render account details
   */
  renderAccountDetails() {
    const container = document.getElementById('account-details-container');
    if (!container) return;
    
    // Get selected account data
    const account = this.accounts.find(a => a.id === this.selectedAccount);
    
    // Create content
    const content = document.createElement('div');
    
    if (!account) {
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = 'Select an account to view details';
      content.appendChild(placeholder);
    } else {
      // Account details list
      const detailsList = document.createElement('dl');
      detailsList.className = 'row';
      
      // Helper function to add a detail item
      const addDetail = (term, value, colSize = 6) => {
        const dtCol = document.createElement('div');
        dtCol.className = `col-${colSize}`;
        
        const dt = document.createElement('dt');
        dt.className = 'text-muted';
        dt.textContent = term;
        
        const dd = document.createElement('dd');
        dd.className = 'h5';
        
        if (typeof value === 'string') {
          dd.textContent = value;
        } else {
          dd.appendChild(value);
        }
        
        dtCol.appendChild(dt);
        dtCol.appendChild(dd);
        detailsList.appendChild(dtCol);
      };
      
      // Account ID
      addDetail('Account ID', account.id, 12);
      
      // Cash
      addDetail('Cash', this.formatCurrency(account.cash));
      
      // Equity
      addDetail('Equity', this.formatCurrency(account.equity));
      
      // Buying Power
      const buyingPowerValue = document.createElement('span');
      buyingPowerValue.textContent = this.formatCurrency(account.buying_power);
      
      // Add day trading buying power if available
      if (account.day_trading_buying_power) {
        const dtbpSpan = document.createElement('span');
        dtbpSpan.className = 'text-muted small ms-2';
        dtbpSpan.textContent = `(Day Trading: ${this.formatCurrency(account.day_trading_buying_power)})`;
        buyingPowerValue.appendChild(dtbpSpan);
      }
      
      addDetail('Buying Power', buyingPowerValue);
      
      // Margin Used
      addDetail('Margin Used', this.formatCurrency(account.margin_used));
      
      // Margin Available
      addDetail('Margin Available', this.formatCurrency(account.margin_available));
      
      // Margin Utilization
      const marginUtilization = (account.margin_used / account.equity) * 100;
      
      const marginUtilizationValue = document.createElement('div');
      
      const marginText = document.createElement('span');
      marginText.textContent = this.formatPercentage(marginUtilization);
      marginUtilizationValue.appendChild(marginText);
      
      // Add progress bar
      const marginProgress = document.createElement('div');
      marginProgress.className = 'progress mt-2';
      marginProgress.style.height = '6px';
      
      const marginBar = document.createElement('div');
      marginBar.className = 'progress-bar';
      marginBar.style.width = `${marginUtilization}%`;
      
      // Set color based on utilization
      if (marginUtilization < 25) {
        marginBar.classList.add('bg-success');
      } else if (marginUtilization < 50) {
        marginBar.classList.add('bg-info');
      } else if (marginUtilization < 75) {
        marginBar.classList.add('bg-warning');
      } else {
        marginBar.classList.add('bg-danger');
      }
      
      marginProgress.appendChild(marginBar);
      marginUtilizationValue.appendChild(marginProgress);
      
      addDetail('Margin Utilization', marginUtilizationValue, 12);
      
      // Pattern Day Trader Status
      const pdtStatus = account.pattern_day_trader ? 'Yes' : 'No';
      const pdtBadge = document.createElement('span');
      pdtBadge.className = `badge ${account.pattern_day_trader ? 'bg-warning' : 'bg-success'}`;
      pdtBadge.textContent = pdtStatus;
      
      addDetail('Pattern Day Trader', pdtBadge);
      
      // Created Date
      const createdDate = new Date(account.created_at).toLocaleDateString();
      addDetail('Created', createdDate);
      
      content.appendChild(detailsList);
      
      // Add connect/disconnect button
      const actionButton = document.createElement('button');
      actionButton.className = `btn ${account.status.toLowerCase() === 'active' ? 'btn-danger' : 'btn-success'} mt-3`;
      actionButton.textContent = account.status.toLowerCase() === 'active' ? 'Disconnect Account' : 'Connect Account';
      
      actionButton.addEventListener('click', () => {
        // In a real app, this would call an API to connect/disconnect the account
        alert(`${account.status.toLowerCase() === 'active' ? 'Disconnect' : 'Connect'} account ${account.name} (${account.id})`);
      });
      
      content.appendChild(actionButton);
    }
    
    // Create card with content
    const card = new Card({
      title: account ? `${account.name} Details` : 'Account Details',
      subtitle: account ? `${account.broker} - ${account.type}` : '',
      loading: this.isLoading
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
  }

  /**
   * Update account details with current data
   */
  updateAccountDetails() {
    const container = document.getElementById('account-details-container');
    if (!container) return;
    
    this.renderAccountDetails();
  }

  /**
   * Render balance chart
   */
  renderBalanceChart() {
    const container = document.getElementById('balance-chart-container');
    if (!container) return;
    
    // Create timeframe selector
    const timeframeSelector = document.createElement('div');
    timeframeSelector.className = 'btn-group btn-group-sm mb-3';
    
    const timeframes = [
      { value: '1w', label: '1W' },
      { value: '1m', label: '1M' },
      { value: '3m', label: '3M' },
      { value: '6m', label: '6M' },
      { value: '1y', label: '1Y' },
      { value: 'all', label: 'All' }
    ];
    
    timeframes.forEach(tf => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `btn ${this.timeframe === tf.value ? 'btn-primary' : 'btn-outline-primary'}`;
      button.textContent = tf.label;
      button.addEventListener('click', () => {
        this.timeframe = tf.value;
        
        if (this.selectedAccount) {
          this.loadAccountHistory(this.selectedAccount);
        }
      });
      
      timeframeSelector.appendChild(button);
    });
    
    // Create chart container
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    // Create content with timeframe selector and chart
    const content = document.createElement('div');
    content.appendChild(timeframeSelector);
    content.appendChild(chartContainer);
    
    // Get selected account data
    const account = this.accounts.find(a => a.id === this.selectedAccount);
    
    // Create card with chart
    const card = new Card({
      title: account ? `${account.name} Balance History` : 'Balance History',
      loading: this.isLoading,
      onRefresh: (callback) => {
        if (this.selectedAccount) {
          this.loadAccountHistory(this.selectedAccount).then(callback);
        } else {
          callback();
        }
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
    
    // Create chart if we have history data
    if (this.accountHistory && this.accountHistory.length > 0) {
      // Prepare chart data
      const chartData = {
        labels: this.accountHistory.map(h => new Date(h.date).toLocaleDateString()),
        datasets: [
          {
            label: 'Equity',
            data: this.accountHistory.map(h => h.equity),
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.1
          },
          {
            label: 'Cash',
            data: this.accountHistory.map(h => h.cash),
            borderColor: 'rgb(16, 185, 129)',
            backgroundColor: 'rgba(16, 185, 129, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.1
          }
        ]
      };
      
      // Create chart
      this.balanceChart = new Chart({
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
      
      chartContainer.appendChild(this.balanceChart.render());
    } else {
      // Show placeholder if no data
      const placeholder = document.createElement('div');
      placeholder.className = 'text-center py-5 text-muted';
      placeholder.textContent = this.selectedAccount ? 'No balance history available' : 'Select an account to view balance history';
      chartContainer.appendChild(placeholder);
    }
  }

  /**
   * Update balance chart with current data
   */
  updateBalanceChart() {
    const container = document.getElementById('balance-chart-container');
    if (!container) return;
    
    this.renderBalanceChart();
  }
}

export default AccountsOverview;
