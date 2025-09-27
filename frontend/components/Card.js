/**
 * Card Component
 * 
 * Reusable card component for displaying content in a consistent format
 */

class Card {
  /**
   * Create a new Card component
   * @param {Object} options - Card options
   * @param {string} options.title - Card title
   * @param {string} options.subtitle - Card subtitle (optional)
   * @param {string} options.className - Additional CSS classes (optional)
   * @param {boolean} options.collapsible - Whether the card can be collapsed (optional)
   * @param {boolean} options.loading - Whether the card is in loading state (optional)
   * @param {Function} options.onRefresh - Refresh callback function (optional)
   */
  constructor(options = {}) {
    this.title = options.title || '';
    this.subtitle = options.subtitle || '';
    this.className = options.className || '';
    this.collapsible = options.collapsible || false;
    this.loading = options.loading || false;
    this.onRefresh = options.onRefresh || null;
    this.collapsed = false;
    this.element = null;
    this.contentElement = null;
  }

  /**
   * Toggle card collapsed state
   */
  toggleCollapse() {
    this.collapsed = !this.collapsed;
    if (this.contentElement) {
      this.contentElement.style.display = this.collapsed ? 'none' : 'block';
      
      // Update collapse icon
      const collapseIcon = this.element.querySelector('.card-collapse-icon');
      if (collapseIcon) {
        collapseIcon.innerHTML = this.collapsed ? 
          '<i class="bi bi-chevron-down"></i>' : 
          '<i class="bi bi-chevron-up"></i>';
      }
    }
  }

  /**
   * Set loading state
   * @param {boolean} isLoading - Whether the card is loading
   */
  setLoading(isLoading) {
    this.loading = isLoading;
    if (this.element) {
      const loadingOverlay = this.element.querySelector('.card-loading-overlay');
      if (loadingOverlay) {
        loadingOverlay.style.display = isLoading ? 'flex' : 'none';
      }
    }
  }

  /**
   * Refresh card content
   */
  refresh() {
    if (typeof this.onRefresh === 'function') {
      this.setLoading(true);
      this.onRefresh(() => {
        this.setLoading(false);
      });
    }
  }

  /**
   * Render card header
   * @returns {HTMLElement} - Card header element
   */
  renderHeader() {
    const header = document.createElement('div');
    header.className = 'card-header';

    // Title area
    const titleArea = document.createElement('div');
    titleArea.className = 'card-title-area';

    const title = document.createElement('h5');
    title.className = 'card-title';
    title.textContent = this.title;
    titleArea.appendChild(title);

    if (this.subtitle) {
      const subtitle = document.createElement('div');
      subtitle.className = 'card-subtitle text-muted';
      subtitle.textContent = this.subtitle;
      titleArea.appendChild(subtitle);
    }

    header.appendChild(titleArea);

    // Actions area
    const actionsArea = document.createElement('div');
    actionsArea.className = 'card-actions';

    if (this.onRefresh) {
      const refreshButton = document.createElement('button');
      refreshButton.className = 'btn btn-sm btn-icon';
      refreshButton.innerHTML = '<i class="bi bi-arrow-clockwise"></i>';
      refreshButton.addEventListener('click', () => this.refresh());
      actionsArea.appendChild(refreshButton);
    }

    if (this.collapsible) {
      const collapseButton = document.createElement('button');
      collapseButton.className = 'btn btn-sm btn-icon card-collapse-icon';
      collapseButton.innerHTML = '<i class="bi bi-chevron-up"></i>';
      collapseButton.addEventListener('click', () => this.toggleCollapse());
      actionsArea.appendChild(collapseButton);
    }

    header.appendChild(actionsArea);
    return header;
  }

  /**
   * Render card content
   * @param {HTMLElement|string} content - Card content
   * @returns {HTMLElement} - Card content element
   */
  renderContent(content) {
    const contentElement = document.createElement('div');
    contentElement.className = 'card-body';
    
    if (typeof content === 'string') {
      contentElement.innerHTML = content;
    } else if (content instanceof HTMLElement) {
      contentElement.appendChild(content);
    }
    
    return contentElement;
  }

  /**
   * Render loading overlay
   * @returns {HTMLElement} - Loading overlay element
   */
  renderLoadingOverlay() {
    const overlay = document.createElement('div');
    overlay.className = 'card-loading-overlay';
    overlay.style.display = this.loading ? 'flex' : 'none';
    
    const spinner = document.createElement('div');
    spinner.className = 'spinner-border text-primary';
    spinner.setAttribute('role', 'status');
    
    const srOnly = document.createElement('span');
    srOnly.className = 'visually-hidden';
    srOnly.textContent = 'Loading...';
    
    spinner.appendChild(srOnly);
    overlay.appendChild(spinner);
    
    return overlay;
  }

  /**
   * Render card
   * @param {HTMLElement|string} content - Card content
   * @returns {HTMLElement} - Card element
   */
  render(content) {
    const card = document.createElement('div');
    card.className = `card ${this.className}`;
    
    // Add header
    card.appendChild(this.renderHeader());
    
    // Add content
    this.contentElement = this.renderContent(content);
    card.appendChild(this.contentElement);
    
    // Add loading overlay
    card.appendChild(this.renderLoadingOverlay());
    
    this.element = card;
    return card;
  }
}

export default Card;
