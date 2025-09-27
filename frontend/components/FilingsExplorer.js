/**
 * Filings Explorer Component
 * 
 * Displays insider trading filings with transaction size highlighting,
 * insider relationship visualization, and sector filtering
 */

import apiService from '../services/api.service.js';
import Card from './Card.js';
import DataTable from './DataTable.js';
import Chart from './Chart.js';

class FilingsExplorer {
  /**
   * Create a new FilingsExplorer component
   * @param {Object} options - Explorer options
   * @param {string} options.containerId - Container element ID
   * @param {Function} options.onFilingClick - Filing click callback (optional)
   */
  constructor(options = {}) {
    this.containerId = options.containerId;
    this.onFilingClick = options.onFilingClick;
    
    this.filings = [];
    this.container = null;
    this.filingsTable = null;
    this.sectorChart = null;
    this.relationshipNetwork = null;
    
    this.isLoading = true;
    this.filters = {
      formType: 'all',
      transactionType: 'all',
      minValue: 0,
      sectors: [],
      dateRange: '30d'
    };
  }

  /**
   * Initialize explorer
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
    await this.loadFilings();
  }

  /**
   * Render explorer structure
   */
  renderStructure() {
    this.container.innerHTML = '';
    
    // Create dashboard grid
    const dashboardGrid = document.createElement('div');
    dashboardGrid.className = 'dashboard-grid';
    
    // Filters card (top)
    const filtersContainer = document.createElement('div');
    filtersContainer.className = 'col-span-12';
    filtersContainer.id = 'filings-filters-container';
    dashboardGrid.appendChild(filtersContainer);
    
    // Sector distribution chart (left)
    const sectorChartContainer = document.createElement('div');
    sectorChartContainer.className = 'col-span-6';
    sectorChartContainer.id = 'filings-sector-container';
    dashboardGrid.appendChild(sectorChartContainer);
    
    // Insider relationship network (right)
    const relationshipContainer = document.createElement('div');
    relationshipContainer.className = 'col-span-6';
    relationshipContainer.id = 'filings-relationship-container';
    dashboardGrid.appendChild(relationshipContainer);
    
    // Filings table (bottom)
    const filingsTableContainer = document.createElement('div');
    filingsTableContainer.className = 'col-span-12';
    filingsTableContainer.id = 'filings-table-container';
    dashboardGrid.appendChild(filingsTableContainer);
    
    this.container.appendChild(dashboardGrid);
    
    // Render components with loading state
    this.renderFiltersCard();
    this.renderSectorChart();
    this.renderRelationshipNetwork();
    this.renderFilingsTable();
  }

  /**
   * Load filings data from API
   */
  async loadFilings() {
    try {
      this.isLoading = true;
      this.updateLoadingState();
      
      // Build query parameters based on filters
      const params = {};
      
      if (this.filters.formType !== 'all') {
        params.form_type = this.filters.formType;
      }
      
      if (this.filters.transactionType !== 'all') {
        params.transaction_type = this.filters.transactionType;
      }
      
      if (this.filters.minValue > 0) {
        params.min_value = this.filters.minValue;
      }
      
      if (this.filters.sectors.length > 0) {
        params.sectors = this.filters.sectors.join(',');
      }
      
      if (this.filters.dateRange) {
        params.date_range = this.filters.dateRange;
      }
      
      const response = await apiService.get('/api/filings/', params);
      this.filings = response.data || [];
      
      this.isLoading = false;
      this.updateComponents();
    } catch (error) {
      console.error('Error loading filings:', error);
      this.isLoading = false;
      this.updateLoadingState();
    }
  }

  /**
   * Update all components with current data
   */
  updateComponents() {
    this.updateLoadingState();
    this.updateFiltersCard();
    this.updateSectorChart();
    this.updateRelationshipNetwork();
    this.updateFilingsTable();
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
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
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
      day: 'numeric'
    }).format(date);
  }

  /**
   * Get transaction value CSS class based on size
   * @param {number} value - Transaction value
   * @returns {string} - CSS class name
   */
  getTransactionValueClass(value) {
    if (value >= 1000000) return 'transaction-value-xlarge';
    if (value >= 500000) return 'transaction-value-large';
    if (value >= 100000) return 'transaction-value-medium';
    return 'transaction-value-small';
  }

  /**
   * Render filters card
   */
  renderFiltersCard() {
    const container = document.getElementById('filings-filters-container');
    if (!container) return;
    
    // Create filter form
    const filterForm = document.createElement('form');
    filterForm.className = 'row g-3';
    
    // Form type filter
    const formTypeCol = document.createElement('div');
    formTypeCol.className = 'col-md-2';
    
    const formTypeLabel = document.createElement('label');
    formTypeLabel.className = 'form-label';
    formTypeLabel.textContent = 'Form Type';
    
    const formTypeSelect = document.createElement('select');
    formTypeSelect.className = 'form-select';
    formTypeSelect.id = 'form-type-filter';
    
    const formTypeOptions = [
      { value: 'all', label: 'All Forms' },
      { value: '4', label: 'Form 4' },
      { value: '3', label: 'Form 3' },
      { value: '5', label: 'Form 5' }
    ];
    
    formTypeOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.formType === option.value;
      formTypeSelect.appendChild(optionElement);
    });
    
    formTypeSelect.addEventListener('change', (e) => {
      this.filters.formType = e.target.value;
      this.loadFilings();
    });
    
    formTypeCol.appendChild(formTypeLabel);
    formTypeCol.appendChild(formTypeSelect);
    filterForm.appendChild(formTypeCol);
    
    // Transaction type filter
    const transactionTypeCol = document.createElement('div');
    transactionTypeCol.className = 'col-md-2';
    
    const transactionTypeLabel = document.createElement('label');
    transactionTypeLabel.className = 'form-label';
    transactionTypeLabel.textContent = 'Transaction Type';
    
    const transactionTypeSelect = document.createElement('select');
    transactionTypeSelect.className = 'form-select';
    transactionTypeSelect.id = 'transaction-type-filter';
    
    const transactionTypeOptions = [
      { value: 'all', label: 'All Types' },
      { value: 'P', label: 'Purchase' },
      { value: 'S', label: 'Sale' },
      { value: 'A', label: 'Grant/Award' },
      { value: 'D', label: 'Disposition' },
      { value: 'G', label: 'Gift' }
    ];
    
    transactionTypeOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.transactionType === option.value;
      transactionTypeSelect.appendChild(optionElement);
    });
    
    transactionTypeSelect.addEventListener('change', (e) => {
      this.filters.transactionType = e.target.value;
      this.loadFilings();
    });
    
    transactionTypeCol.appendChild(transactionTypeLabel);
    transactionTypeCol.appendChild(transactionTypeSelect);
    filterForm.appendChild(transactionTypeCol);
    
    // Min value filter
    const minValueCol = document.createElement('div');
    minValueCol.className = 'col-md-2';
    
    const minValueLabel = document.createElement('label');
    minValueLabel.className = 'form-label';
    minValueLabel.textContent = 'Min Value';
    
    const minValueSelect = document.createElement('select');
    minValueSelect.className = 'form-select';
    minValueSelect.id = 'min-value-filter';
    
    const minValueOptions = [
      { value: 0, label: 'Any Value' },
      { value: 10000, label: '$10,000+' },
      { value: 50000, label: '$50,000+' },
      { value: 100000, label: '$100,000+' },
      { value: 500000, label: '$500,000+' },
      { value: 1000000, label: '$1,000,000+' }
    ];
    
    minValueOptions.forEach(option => {
      const optionElement = document.createElement('option');
      optionElement.value = option.value;
      optionElement.textContent = option.label;
      optionElement.selected = this.filters.minValue === option.value;
      minValueSelect.appendChild(optionElement);
    });
    
    minValueSelect.addEventListener('change', (e) => {
      this.filters.minValue = parseInt(e.target.value, 10);
      this.loadFilings();
    });
    
    minValueCol.appendChild(minValueLabel);
    minValueCol.appendChild(minValueSelect);
    filterForm.appendChild(minValueCol);
    
    // Date range filter
    const dateRangeCol = document.createElement('div');
    dateRangeCol.className = 'col-md-2';
    
    const dateRangeLabel = document.createElement('label');
    dateRangeLabel.className = 'form-label';
    dateRangeLabel.textContent = 'Date Range';
    
    const dateRangeSelect = document.createElement('select');
    dateRangeSelect.className = 'form-select';
    dateRangeSelect.id = 'date-range-filter';
    
    const dateRangeOptions = [
      { value: '7d', label: 'Last 7 Days' },
      { value: '30d', label: 'Last 30 Days' },
      { value: '90d', label: 'Last 90 Days' },
      { value: '180d', label: 'Last 180 Days' },
      { value: '1y', label: 'Last Year' },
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
      this.loadFilings();
    });
    
    dateRangeCol.appendChild(dateRangeLabel);
    dateRangeCol.appendChild(dateRangeSelect);
    filterForm.appendChild(dateRangeCol);
    
    // Sector filter (multi-select)
    const sectorCol = document.createElement('div');
    sectorCol.className = 'col-md-3';
    
    const sectorLabel = document.createElement('label');
    sectorLabel.className = 'form-label';
    sectorLabel.textContent = 'Sectors';
    
    const sectorSelect = document.createElement('select');
    sectorSelect.className = 'form-select';
    sectorSelect.id = 'sector-filter';
    sectorSelect.multiple = true;
    sectorSelect.size = 1;
    
    // We'll populate sectors dynamically from the data
    const sectors = [...new Set(this.filings.map(filing => filing.sector))].filter(Boolean).sort();
    
    sectors.forEach(sector => {
      const optionElement = document.createElement('option');
      optionElement.value = sector;
      optionElement.textContent = sector;
      optionElement.selected = this.filters.sectors.includes(sector);
      sectorSelect.appendChild(optionElement);
    });
    
    sectorSelect.addEventListener('change', (e) => {
      this.filters.sectors = Array.from(e.target.selectedOptions).map(option => option.value);
      this.loadFilings();
    });
    
    sectorCol.appendChild(sectorLabel);
    sectorCol.appendChild(sectorSelect);
    filterForm.appendChild(sectorCol);
    
    // Apply button
    const buttonCol = document.createElement('div');
    buttonCol.className = 'col-md-1 d-flex align-items-end';
    
    const resetButton = document.createElement('button');
    resetButton.type = 'button';
    resetButton.className = 'btn btn-outline-secondary';
    resetButton.textContent = 'Reset';
    resetButton.addEventListener('click', () => {
      this.filters = {
        formType: 'all',
        transactionType: 'all',
        minValue: 0,
        sectors: [],
        dateRange: '30d'
      };
      
      this.updateFiltersCard();
      this.loadFilings();
    });
    
    buttonCol.appendChild(resetButton);
    filterForm.appendChild(buttonCol);
    
    // Create card with filter form
    const card = new Card({
      title: 'Filings Filters',
      loading: this.isLoading
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(filterForm));
  }

  /**
   * Update filters card with current data
   */
  updateFiltersCard() {
    const container = document.getElementById('filings-filters-container');
    if (!container) return;
    
    this.renderFiltersCard();
  }

  /**
   * Render sector chart
   */
  renderSectorChart() {
    const container = document.getElementById('filings-sector-container');
    if (!container) return;
    
    // Group filings by sector
    const sectorData = {};
    this.filings.forEach(filing => {
      const sector = filing.sector || 'Unknown';
      if (!sectorData[sector]) {
        sectorData[sector] = {
          count: 0,
          value: 0
        };
      }
      sectorData[sector].count += 1;
      sectorData[sector].value += filing.transaction_value || 0;
    });
    
    // Convert to chart data
    const sectors = Object.keys(sectorData).sort((a, b) => 
      sectorData[b].value - sectorData[a].value
    );
    
    const chartData = {
      labels: sectors,
      datasets: [
        {
          label: 'Transaction Value ($)',
          data: sectors.map(sector => sectorData[sector].value),
          backgroundColor: 'rgba(59, 130, 246, 0.7)',
          borderColor: 'rgb(59, 130, 246)',
          borderWidth: 1,
          yAxisID: 'y'
        },
        {
          label: 'Number of Filings',
          data: sectors.map(sector => sectorData[sector].count),
          backgroundColor: 'rgba(16, 185, 129, 0.7)',
          borderColor: 'rgb(16, 185, 129)',
          borderWidth: 1,
          yAxisID: 'y1'
        }
      ]
    };
    
    // Create card with chart
    const card = new Card({
      title: 'Sector Distribution',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadFilings().then(callback);
      }
    });
    
    const chartContainer = document.createElement('div');
    chartContainer.style.height = '300px';
    
    container.innerHTML = '';
    container.appendChild(card.render(chartContainer));
    
    // Create chart
    this.sectorChart = new Chart({
      type: 'bar',
      data: chartData,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            type: 'linear',
            display: true,
            position: 'left',
            title: {
              display: true,
              text: 'Transaction Value ($)'
            },
            ticks: {
              callback: (value) => {
                if (value >= 1000000) {
                  return `$${(value / 1000000).toFixed(1)}M`;
                } else if (value >= 1000) {
                  return `$${(value / 1000).toFixed(1)}K`;
                }
                return `$${value}`;
              }
            }
          },
          y1: {
            type: 'linear',
            display: true,
            position: 'right',
            title: {
              display: true,
              text: 'Number of Filings'
            },
            grid: {
              drawOnChartArea: false
            }
          },
          x: {
            ticks: {
              maxRotation: 45,
              minRotation: 45
            }
          }
        }
      }
    });
    
    chartContainer.appendChild(this.sectorChart.render());
  }

  /**
   * Update sector chart with current data
   */
  updateSectorChart() {
    if (!this.sectorChart) return;
    
    const container = document.getElementById('filings-sector-container');
    if (!container) return;
    
    this.renderSectorChart();
  }

  /**
   * Render insider relationship network
   */
  renderRelationshipNetwork() {
    const container = document.getElementById('filings-relationship-container');
    if (!container) return;
    
    // Group filings by insider
    const insiderData = {};
    this.filings.forEach(filing => {
      const insiderName = filing.insider_name;
      if (!insiderName) return;
      
      if (!insiderData[insiderName]) {
        insiderData[insiderName] = {
          name: insiderName,
          title: filing.insider_title || 'Unknown',
          companies: new Set(),
          transactionCount: 0,
          totalValue: 0
        };
      }
      
      insiderData[insiderName].companies.add(filing.company_name || filing.ticker);
      insiderData[insiderName].transactionCount += 1;
      insiderData[insiderName].totalValue += filing.transaction_value || 0;
    });
    
    // Convert to array and sort by total value
    const insiders = Object.values(insiderData)
      .map(insider => ({
        ...insider,
        companies: Array.from(insider.companies)
      }))
      .sort((a, b) => b.totalValue - a.totalValue)
      .slice(0, 10); // Top 10 insiders
    
    // Create content
    const content = document.createElement('div');
    content.className = 'relationship-network';
    
    if (insiders.length === 0) {
      const emptyState = document.createElement('div');
      emptyState.className = 'text-center py-4 text-muted';
      emptyState.textContent = this.isLoading ? 'Loading data...' : 'No insider data available';
      content.appendChild(emptyState);
    } else {
      // Create table
      const table = document.createElement('table');
      table.className = 'table table-sm';
      
      // Table header
      const thead = document.createElement('thead');
      const headerRow = document.createElement('tr');
      
      const nameHeader = document.createElement('th');
      nameHeader.textContent = 'Insider';
      headerRow.appendChild(nameHeader);
      
      const titleHeader = document.createElement('th');
      titleHeader.textContent = 'Title';
      headerRow.appendChild(titleHeader);
      
      const valueHeader = document.createElement('th');
      valueHeader.textContent = 'Total Value';
      headerRow.appendChild(valueHeader);
      
      const countHeader = document.createElement('th');
      countHeader.textContent = 'Transactions';
      headerRow.appendChild(countHeader);
      
      thead.appendChild(headerRow);
      table.appendChild(thead);
      
      // Table body
      const tbody = document.createElement('tbody');
      
      insiders.forEach(insider => {
        const row = document.createElement('tr');
        
        const nameCell = document.createElement('td');
        nameCell.textContent = insider.name;
        row.appendChild(nameCell);
        
        const titleCell = document.createElement('td');
        titleCell.textContent = insider.title;
        row.appendChild(titleCell);
        
        const valueCell = document.createElement('td');
        valueCell.textContent = this.formatCurrency(insider.totalValue);
        row.appendChild(valueCell);
        
        const countCell = document.createElement('td');
        countCell.textContent = insider.transactionCount;
        row.appendChild(countCell);
        
        tbody.appendChild(row);
      });
      
      table.appendChild(tbody);
      content.appendChild(table);
    }
    
    // Create card with content
    const card = new Card({
      title: 'Top Insiders',
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadFilings().then(callback);
      }
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(content));
  }

  /**
   * Update relationship network with current data
   */
  updateRelationshipNetwork() {
    const container = document.getElementById('filings-relationship-container');
    if (!container) return;
    
    this.renderRelationshipNetwork();
  }

  /**
   * Render filings table
   */
  renderFilingsTable() {
    const container = document.getElementById('filings-table-container');
    if (!container) return;
    
    // Define columns
    const columns = [
      {
        key: 'filing_date',
        label: 'Filing Date',
        sortable: true,
        formatter: (value) => this.formatDate(value)
      },
      {
        key: 'ticker',
        label: 'Ticker',
        sortable: true
      },
      {
        key: 'company_name',
        label: 'Company',
        sortable: true
      },
      {
        key: 'insider_name',
        label: 'Insider',
        sortable: true
      },
      {
        key: 'insider_title',
        label: 'Title',
        sortable: true
      },
      {
        key: 'transaction_type',
        label: 'Type',
        sortable: true,
        formatter: (value) => {
          let badge = 'bg-secondary';
          let label = value;
          
          switch (value) {
            case 'P':
              badge = 'bg-success';
              label = 'Purchase';
              break;
            case 'S':
              badge = 'bg-danger';
              label = 'Sale';
              break;
            case 'A':
              badge = 'bg-info';
              label = 'Award';
              break;
            case 'D':
              badge = 'bg-warning';
              label = 'Disposition';
              break;
            case 'G':
              badge = 'bg-primary';
              label = 'Gift';
              break;
          }
          
          return `<span class="badge ${badge}">${label}</span>`;
        }
      },
      {
        key: 'transaction_shares',
        label: 'Shares',
        sortable: true,
        formatter: (value) => value.toLocaleString()
      },
      {
        key: 'transaction_price',
        label: 'Price',
        sortable: true,
        formatter: (value) => value ? `$${value.toFixed(2)}` : 'N/A'
      },
      {
        key: 'transaction_value',
        label: 'Value',
        sortable: true,
        formatter: (value) => {
          const valueClass = this.getTransactionValueClass(value);
          return `<span class="${valueClass}">${this.formatCurrency(value)}</span>`;
        }
      },
      {
        key: 'sector',
        label: 'Sector',
        sortable: true
      }
    ];
    
    // Create card with table
    const card = new Card({
      title: 'Insider Filings',
      subtitle: `${this.filings.length} filings found`,
      loading: this.isLoading,
      onRefresh: (callback) => {
        this.loadFilings().then(callback);
      }
    });
    
    // Create table
    this.filingsTable = new DataTable({
      columns,
      data: this.filings,
      sortable: true,
      filterable: true,
      pageable: true,
      pageSize: 15,
      onRowClick: this.onFilingClick
    });
    
    container.innerHTML = '';
    container.appendChild(card.render(this.filingsTable.render()));
  }

  /**
   * Update filings table with current data
   */
  updateFilingsTable() {
    if (!this.filingsTable) return;
    
    const container = document.getElementById('filings-table-container');
    if (!container) return;
    
    this.renderFilingsTable();
  }
}

export default FilingsExplorer;
