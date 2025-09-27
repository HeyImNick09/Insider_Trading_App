/**
 * DataTable Component
 * 
 * Reusable data table component with sorting, filtering, and pagination
 */

class DataTable {
  /**
   * Create a new DataTable component
   * @param {Object} options - DataTable options
   * @param {Array} options.columns - Column definitions
   * @param {Array} options.data - Data array
   * @param {string} options.className - Additional CSS classes (optional)
   * @param {boolean} options.sortable - Whether the table is sortable (optional)
   * @param {boolean} options.filterable - Whether the table is filterable (optional)
   * @param {boolean} options.pageable - Whether the table is pageable (optional)
   * @param {number} options.pageSize - Number of rows per page (optional)
   * @param {Function} options.onRowClick - Row click callback function (optional)
   */
  constructor(options = {}) {
    this.columns = options.columns || [];
    this.data = options.data || [];
    this.className = options.className || '';
    this.sortable = options.sortable !== false;
    this.filterable = options.filterable !== false;
    this.pageable = options.pageable !== false;
    this.pageSize = options.pageSize || 10;
    this.onRowClick = options.onRowClick || null;
    
    this.currentPage = 1;
    this.totalPages = Math.ceil(this.data.length / this.pageSize);
    this.sortColumn = null;
    this.sortDirection = 'asc';
    this.filterText = '';
    
    this.element = null;
    this.tableBody = null;
    this.paginationElement = null;
  }

  /**
   * Get filtered and sorted data
   * @returns {Array} - Filtered and sorted data
   */
  getProcessedData() {
    // Apply filtering
    let filteredData = this.data;
    if (this.filterText) {
      const filterLower = this.filterText.toLowerCase();
      filteredData = this.data.filter(row => {
        return Object.values(row).some(value => {
          if (value === null || value === undefined) return false;
          return String(value).toLowerCase().includes(filterLower);
        });
      });
    }
    
    // Apply sorting
    if (this.sortColumn) {
      const sortCol = this.sortColumn;
      const sortDir = this.sortDirection;
      
      filteredData = [...filteredData].sort((a, b) => {
        const valueA = a[sortCol];
        const valueB = b[sortCol];
        
        // Handle null/undefined values
        if (valueA === null || valueA === undefined) return sortDir === 'asc' ? -1 : 1;
        if (valueB === null || valueB === undefined) return sortDir === 'asc' ? 1 : -1;
        
        // Compare based on value type
        if (typeof valueA === 'number' && typeof valueB === 'number') {
          return sortDir === 'asc' ? valueA - valueB : valueB - valueA;
        }
        
        // Default string comparison
        const strA = String(valueA).toLowerCase();
        const strB = String(valueB).toLowerCase();
        
        return sortDir === 'asc' 
          ? strA.localeCompare(strB) 
          : strB.localeCompare(strA);
      });
    }
    
    // Update total pages
    this.totalPages = Math.ceil(filteredData.length / this.pageSize);
    if (this.currentPage > this.totalPages) {
      this.currentPage = Math.max(1, this.totalPages);
    }
    
    // Apply pagination
    const startIndex = (this.currentPage - 1) * this.pageSize;
    const endIndex = startIndex + this.pageSize;
    
    return filteredData.slice(startIndex, endIndex);
  }

  /**
   * Sort data by column
   * @param {string} columnKey - Column key to sort by
   */
  sort(columnKey) {
    if (this.sortColumn === columnKey) {
      // Toggle direction if already sorting by this column
      this.sortDirection = this.sortDirection === 'asc' ? 'desc' : 'asc';
    } else {
      // Set new sort column and default to ascending
      this.sortColumn = columnKey;
      this.sortDirection = 'asc';
    }
    
    this.updateTable();
    this.updateSortIndicators();
  }

  /**
   * Update sort indicator icons
   */
  updateSortIndicators() {
    if (!this.element) return;
    
    // Remove all sort indicators
    const headers = this.element.querySelectorAll('th');
    headers.forEach(header => {
      header.querySelectorAll('.sort-indicator').forEach(el => el.remove());
    });
    
    // Add indicator to current sort column
    if (this.sortColumn) {
      const sortHeader = Array.from(headers).find(
        header => header.dataset.column === this.sortColumn
      );
      
      if (sortHeader) {
        const indicator = document.createElement('span');
        indicator.className = 'sort-indicator ms-1';
        indicator.innerHTML = this.sortDirection === 'asc' 
          ? '<i class="bi bi-arrow-up"></i>' 
          : '<i class="bi bi-arrow-down"></i>';
        
        sortHeader.appendChild(indicator);
      }
    }
  }

  /**
   * Filter data
   * @param {string} text - Filter text
   */
  filter(text) {
    this.filterText = text;
    this.currentPage = 1; // Reset to first page
    this.updateTable();
  }

  /**
   * Go to specific page
   * @param {number} page - Page number
   */
  goToPage(page) {
    if (page < 1 || page > this.totalPages) return;
    
    this.currentPage = page;
    this.updateTable();
    this.updatePagination();
  }

  /**
   * Update table with current data
   */
  updateTable() {
    if (!this.tableBody) return;
    
    // Clear existing rows
    this.tableBody.innerHTML = '';
    
    // Get processed data
    const processedData = this.getProcessedData();
    
    // Create rows
    processedData.forEach(rowData => {
      const row = document.createElement('tr');
      
      // Add click handler if specified
      if (this.onRowClick) {
        row.classList.add('clickable');
        row.addEventListener('click', () => this.onRowClick(rowData));
      }
      
      // Create cells
      this.columns.forEach(column => {
        const cell = document.createElement('td');
        
        // Apply custom formatter if provided
        if (column.formatter) {
          cell.innerHTML = column.formatter(rowData[column.key], rowData);
        } else {
          cell.textContent = rowData[column.key] || '';
        }
        
        // Apply custom classes
        if (column.cellClass) {
          cell.className = column.cellClass;
        }
        
        row.appendChild(cell);
      });
      
      this.tableBody.appendChild(row);
    });
    
    // Show empty state if no data
    if (processedData.length === 0) {
      const emptyRow = document.createElement('tr');
      const emptyCell = document.createElement('td');
      emptyCell.colSpan = this.columns.length;
      emptyCell.className = 'text-center py-4';
      emptyCell.textContent = this.filterText 
        ? 'No matching records found' 
        : 'No data available';
      
      emptyRow.appendChild(emptyCell);
      this.tableBody.appendChild(emptyRow);
    }
    
    // Update pagination
    if (this.pageable) {
      this.updatePagination();
    }
  }

  /**
   * Update pagination controls
   */
  updatePagination() {
    if (!this.paginationElement) return;
    
    this.paginationElement.innerHTML = '';
    
    // Don't show pagination if only one page
    if (this.totalPages <= 1) return;
    
    // Previous button
    const prevButton = document.createElement('li');
    prevButton.className = `page-item ${this.currentPage === 1 ? 'disabled' : ''}`;
    
    const prevLink = document.createElement('a');
    prevLink.className = 'page-link';
    prevLink.href = '#';
    prevLink.innerHTML = '&laquo;';
    prevLink.addEventListener('click', (e) => {
      e.preventDefault();
      this.goToPage(this.currentPage - 1);
    });
    
    prevButton.appendChild(prevLink);
    this.paginationElement.appendChild(prevButton);
    
    // Page numbers
    const maxPages = 5; // Maximum number of page links to show
    let startPage = Math.max(1, this.currentPage - Math.floor(maxPages / 2));
    let endPage = Math.min(this.totalPages, startPage + maxPages - 1);
    
    // Adjust if we're near the end
    if (endPage - startPage + 1 < maxPages) {
      startPage = Math.max(1, endPage - maxPages + 1);
    }
    
    // First page if not included in range
    if (startPage > 1) {
      const firstButton = document.createElement('li');
      firstButton.className = 'page-item';
      
      const firstLink = document.createElement('a');
      firstLink.className = 'page-link';
      firstLink.href = '#';
      firstLink.textContent = '1';
      firstLink.addEventListener('click', (e) => {
        e.preventDefault();
        this.goToPage(1);
      });
      
      firstButton.appendChild(firstLink);
      this.paginationElement.appendChild(firstButton);
      
      // Ellipsis if needed
      if (startPage > 2) {
        const ellipsis = document.createElement('li');
        ellipsis.className = 'page-item disabled';
        
        const ellipsisSpan = document.createElement('span');
        ellipsisSpan.className = 'page-link';
        ellipsisSpan.innerHTML = '&hellip;';
        
        ellipsis.appendChild(ellipsisSpan);
        this.paginationElement.appendChild(ellipsis);
      }
    }
    
    // Page numbers
    for (let i = startPage; i <= endPage; i++) {
      const pageButton = document.createElement('li');
      pageButton.className = `page-item ${i === this.currentPage ? 'active' : ''}`;
      
      const pageLink = document.createElement('a');
      pageLink.className = 'page-link';
      pageLink.href = '#';
      pageLink.textContent = i;
      pageLink.addEventListener('click', (e) => {
        e.preventDefault();
        this.goToPage(i);
      });
      
      pageButton.appendChild(pageLink);
      this.paginationElement.appendChild(pageButton);
    }
    
    // Last page if not included in range
    if (endPage < this.totalPages) {
      // Ellipsis if needed
      if (endPage < this.totalPages - 1) {
        const ellipsis = document.createElement('li');
        ellipsis.className = 'page-item disabled';
        
        const ellipsisSpan = document.createElement('span');
        ellipsisSpan.className = 'page-link';
        ellipsisSpan.innerHTML = '&hellip;';
        
        ellipsis.appendChild(ellipsisSpan);
        this.paginationElement.appendChild(ellipsis);
      }
      
      const lastButton = document.createElement('li');
      lastButton.className = 'page-item';
      
      const lastLink = document.createElement('a');
      lastLink.className = 'page-link';
      lastLink.href = '#';
      lastLink.textContent = this.totalPages;
      lastLink.addEventListener('click', (e) => {
        e.preventDefault();
        this.goToPage(this.totalPages);
      });
      
      lastButton.appendChild(lastLink);
      this.paginationElement.appendChild(lastButton);
    }
    
    // Next button
    const nextButton = document.createElement('li');
    nextButton.className = `page-item ${this.currentPage === this.totalPages ? 'disabled' : ''}`;
    
    const nextLink = document.createElement('a');
    nextLink.className = 'page-link';
    nextLink.href = '#';
    nextLink.innerHTML = '&raquo;';
    nextLink.addEventListener('click', (e) => {
      e.preventDefault();
      this.goToPage(this.currentPage + 1);
    });
    
    nextButton.appendChild(nextLink);
    this.paginationElement.appendChild(nextButton);
  }

  /**
   * Render filter controls
   * @returns {HTMLElement} - Filter controls element
   */
  renderFilterControls() {
    const filterContainer = document.createElement('div');
    filterContainer.className = 'mb-3';
    
    const inputGroup = document.createElement('div');
    inputGroup.className = 'input-group input-group-sm';
    
    const filterLabel = document.createElement('span');
    filterLabel.className = 'input-group-text';
    filterLabel.innerHTML = '<i class="bi bi-search"></i>';
    
    const filterInput = document.createElement('input');
    filterInput.type = 'text';
    filterInput.className = 'form-control';
    filterInput.placeholder = 'Search...';
    filterInput.addEventListener('input', (e) => {
      this.filter(e.target.value);
    });
    
    inputGroup.appendChild(filterLabel);
    inputGroup.appendChild(filterInput);
    filterContainer.appendChild(inputGroup);
    
    return filterContainer;
  }

  /**
   * Render the data table
   * @returns {HTMLElement} - Table container element
   */
  render() {
    const container = document.createElement('div');
    container.className = 'data-table-container';
    
    // Add filter controls if filterable
    if (this.filterable) {
      container.appendChild(this.renderFilterControls());
    }
    
    // Create table
    const tableWrapper = document.createElement('div');
    tableWrapper.className = 'table-responsive';
    
    const table = document.createElement('table');
    table.className = `table ${this.className}`;
    
    // Create header
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    
    this.columns.forEach(column => {
      const th = document.createElement('th');
      th.textContent = column.label || column.key;
      
      // Add sort functionality if sortable
      if (this.sortable && column.sortable !== false) {
        th.classList.add('sortable');
        th.dataset.column = column.key;
        th.addEventListener('click', () => this.sort(column.key));
      }
      
      // Add custom header class if provided
      if (column.headerClass) {
        th.className = column.headerClass;
      }
      
      headerRow.appendChild(th);
    });
    
    thead.appendChild(headerRow);
    table.appendChild(thead);
    
    // Create body
    const tbody = document.createElement('tbody');
    this.tableBody = tbody;
    table.appendChild(tbody);
    
    tableWrapper.appendChild(table);
    container.appendChild(tableWrapper);
    
    // Add pagination if pageable
    if (this.pageable) {
      const paginationContainer = document.createElement('div');
      paginationContainer.className = 'd-flex justify-content-between align-items-center mt-3';
      
      const pageInfo = document.createElement('div');
      pageInfo.className = 'text-muted small';
      
      const pagination = document.createElement('ul');
      pagination.className = 'pagination pagination-sm mb-0';
      this.paginationElement = pagination;
      
      paginationContainer.appendChild(pageInfo);
      paginationContainer.appendChild(pagination);
      container.appendChild(paginationContainer);
    }
    
    this.element = container;
    
    // Initialize table data
    this.updateTable();
    
    return container;
  }
}

export default DataTable;
