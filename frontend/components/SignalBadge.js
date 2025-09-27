/**
 * SignalBadge Component
 * 
 * Specialized component for displaying trading signals with direction and confidence
 */

class SignalBadge {
  /**
   * Create a new SignalBadge component
   * @param {Object} options - SignalBadge options
   * @param {string} options.direction - Signal direction (BUY, SELL, HOLD)
   * @param {number} options.confidence - Confidence score (0-100)
   * @param {string} options.size - Size (sm, md, lg)
   * @param {boolean} options.showConfidence - Whether to show confidence score
   */
  constructor(options = {}) {
    this.direction = options.direction || 'HOLD';
    this.confidence = options.confidence || 0;
    this.size = options.size || 'md';
    this.showConfidence = options.showConfidence !== false;
    
    this.element = null;
  }

  /**
   * Get direction color class
   * @returns {string} - Bootstrap color class
   */
  getDirectionColorClass() {
    switch (this.direction.toUpperCase()) {
      case 'BUY': return 'bg-success';
      case 'SELL': return 'bg-danger';
      case 'HOLD': return 'bg-warning';
      default: return 'bg-secondary';
    }
  }

  /**
   * Get direction icon
   * @returns {string} - Direction icon HTML
   */
  getDirectionIcon() {
    switch (this.direction.toUpperCase()) {
      case 'BUY': return '<i class="bi bi-arrow-up-circle-fill"></i>';
      case 'SELL': return '<i class="bi bi-arrow-down-circle-fill"></i>';
      case 'HOLD': return '<i class="bi bi-dash-circle-fill"></i>';
      default: return '<i class="bi bi-question-circle-fill"></i>';
    }
  }

  /**
   * Get confidence class based on score
   * @returns {string} - Confidence class
   */
  getConfidenceClass() {
    if (this.confidence >= 80) return 'signal-confidence-high';
    if (this.confidence >= 50) return 'signal-confidence-medium';
    return 'signal-confidence-low';
  }

  /**
   * Get size class
   * @returns {string} - Size class
   */
  getSizeClass() {
    switch (this.size) {
      case 'sm': return 'badge-sm';
      case 'lg': return 'badge-lg';
      default: return '';
    }
  }

  /**
   * Update signal
   * @param {string} direction - New direction
   * @param {number} confidence - New confidence score
   */
  updateSignal(direction, confidence) {
    this.direction = direction;
    this.confidence = confidence;
    this.updateElement();
  }

  /**
   * Update element to reflect current state
   */
  updateElement() {
    if (!this.element) return;
    
    // Update direction
    const badge = this.element;
    badge.classList.remove('bg-success', 'bg-danger', 'bg-warning', 'bg-secondary');
    badge.classList.add(this.getDirectionColorClass());
    
    // Update icon
    const icon = badge.querySelector('.signal-icon');
    if (icon) {
      icon.innerHTML = this.getDirectionIcon();
    }
    
    // Update direction text
    const directionText = badge.querySelector('.signal-direction');
    if (directionText) {
      directionText.textContent = this.direction;
    }
    
    // Update confidence
    if (this.showConfidence) {
      const confidenceElement = badge.querySelector('.signal-confidence');
      if (confidenceElement) {
        confidenceElement.textContent = `${this.confidence}%`;
        
        // Update confidence class
        confidenceElement.classList.remove(
          'signal-confidence-high', 
          'signal-confidence-medium', 
          'signal-confidence-low'
        );
        confidenceElement.classList.add(this.getConfidenceClass());
      }
    }
  }

  /**
   * Render signal badge
   * @returns {HTMLElement} - Signal badge element
   */
  render() {
    const badge = document.createElement('span');
    badge.className = `badge ${this.getDirectionColorClass()} ${this.getSizeClass()} d-inline-flex align-items-center`;
    
    // Add icon
    const icon = document.createElement('span');
    icon.className = 'signal-icon me-1';
    icon.innerHTML = this.getDirectionIcon();
    badge.appendChild(icon);
    
    // Add direction text
    const directionText = document.createElement('span');
    directionText.className = 'signal-direction';
    directionText.textContent = this.direction;
    badge.appendChild(directionText);
    
    // Add confidence if enabled
    if (this.showConfidence) {
      const confidenceElement = document.createElement('span');
      confidenceElement.className = `signal-confidence ms-2 ${this.getConfidenceClass()}`;
      confidenceElement.textContent = `${this.confidence}%`;
      badge.appendChild(confidenceElement);
    }
    
    this.element = badge;
    return badge;
  }
}

export default SignalBadge;
