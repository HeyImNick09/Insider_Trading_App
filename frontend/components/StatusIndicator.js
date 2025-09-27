/**
 * StatusIndicator Component
 * 
 * Reusable component for displaying status indicators with different states
 */

class StatusIndicator {
  /**
   * Create a new StatusIndicator component
   * @param {Object} options - StatusIndicator options
   * @param {string} options.status - Status value (success, warning, danger, info)
   * @param {string} options.label - Status label
   * @param {string} options.size - Size (sm, md, lg)
   * @param {boolean} options.showLabel - Whether to show the label
   * @param {boolean} options.pulsing - Whether the indicator should pulse
   */
  constructor(options = {}) {
    this.status = options.status || 'info';
    this.label = options.label || this.getDefaultLabel();
    this.size = options.size || 'md';
    this.showLabel = options.showLabel !== false;
    this.pulsing = options.pulsing || false;
    
    this.element = null;
  }

  /**
   * Get default label based on status
   * @returns {string} - Default label
   */
  getDefaultLabel() {
    switch (this.status) {
      case 'success': return 'Operational';
      case 'warning': return 'Warning';
      case 'danger': return 'Error';
      case 'info': return 'Info';
      default: return 'Unknown';
    }
  }

  /**
   * Get status color class
   * @returns {string} - Bootstrap color class
   */
  getStatusColorClass() {
    switch (this.status) {
      case 'success': return 'bg-success';
      case 'warning': return 'bg-warning';
      case 'danger': return 'bg-danger';
      case 'info': return 'bg-info';
      default: return 'bg-secondary';
    }
  }

  /**
   * Get size class
   * @returns {string} - Size class
   */
  getSizeClass() {
    switch (this.size) {
      case 'sm': return 'status-indicator-sm';
      case 'lg': return 'status-indicator-lg';
      default: return '';
    }
  }

  /**
   * Update status
   * @param {string} status - New status
   * @param {string} label - New label (optional)
   */
  updateStatus(status, label) {
    this.status = status;
    
    if (label) {
      this.label = label;
    } else {
      this.label = this.getDefaultLabel();
    }
    
    this.updateElement();
  }

  /**
   * Update element to reflect current state
   */
  updateElement() {
    if (!this.element) return;
    
    const indicator = this.element.querySelector('.status-indicator-dot');
    if (indicator) {
      // Remove all status classes
      indicator.classList.remove('bg-success', 'bg-warning', 'bg-danger', 'bg-info', 'bg-secondary');
      // Add current status class
      indicator.classList.add(this.getStatusColorClass());
      
      // Update pulsing state
      if (this.pulsing) {
        indicator.classList.add('pulsing');
      } else {
        indicator.classList.remove('pulsing');
      }
    }
    
    const labelElement = this.element.querySelector('.status-indicator-label');
    if (labelElement) {
      labelElement.textContent = this.label;
    }
  }

  /**
   * Set pulsing state
   * @param {boolean} pulsing - Whether the indicator should pulse
   */
  setPulsing(pulsing) {
    this.pulsing = pulsing;
    this.updateElement();
  }

  /**
   * Render status indicator
   * @returns {HTMLElement} - Status indicator element
   */
  render() {
    const container = document.createElement('div');
    container.className = `status-indicator d-inline-flex align-items-center ${this.getSizeClass()}`;
    
    const indicator = document.createElement('span');
    indicator.className = `status-indicator-dot rounded-circle ${this.getStatusColorClass()}`;
    
    if (this.pulsing) {
      indicator.classList.add('pulsing');
    }
    
    container.appendChild(indicator);
    
    if (this.showLabel) {
      const label = document.createElement('span');
      label.className = 'status-indicator-label ms-2';
      label.textContent = this.label;
      container.appendChild(label);
    }
    
    this.element = container;
    return container;
  }
}

export default StatusIndicator;
