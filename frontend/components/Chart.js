/**
 * Chart Component
 * 
 * Reusable chart component using Chart.js for data visualization
 */

class Chart {
  /**
   * Create a new Chart component
   * @param {Object} options - Chart options
   * @param {string} options.type - Chart type (line, bar, pie, etc.)
   * @param {Object} options.data - Chart data
   * @param {Object} options.options - Chart.js options
   * @param {string} options.className - Additional CSS classes (optional)
   * @param {number} options.height - Chart height in pixels (optional)
   * @param {boolean} options.responsive - Whether the chart is responsive (optional)
   * @param {Function} options.onDataPointClick - Data point click callback (optional)
   */
  constructor(options = {}) {
    this.type = options.type || 'line';
    this.data = options.data || { labels: [], datasets: [] };
    this.chartOptions = options.options || {};
    this.className = options.className || '';
    this.height = options.height || 300;
    this.responsive = options.responsive !== false;
    this.onDataPointClick = options.onDataPointClick || null;
    
    this.element = null;
    this.canvas = null;
    this.chartInstance = null;
    
    // Ensure Chart.js is loaded
    this.ensureChartJsLoaded();
  }

  /**
   * Ensure Chart.js is loaded
   */
  ensureChartJsLoaded() {
    if (window.Chart) return Promise.resolve();
    
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/npm/chart.js';
      script.onload = resolve;
      script.onerror = () => reject(new Error('Failed to load Chart.js'));
      document.head.appendChild(script);
    });
  }

  /**
   * Initialize chart
   */
  async initChart() {
    if (!this.canvas) return;
    
    // Ensure Chart.js is loaded
    await this.ensureChartJsLoaded();
    
    // Set default options
    const defaultOptions = {
      responsive: this.responsive,
      maintainAspectRatio: false,
      animation: {
        duration: 500
      },
      plugins: {
        legend: {
          position: 'top',
          labels: {
            boxWidth: 12,
            usePointStyle: true
          }
        },
        tooltip: {
          mode: 'index',
          intersect: false
        }
      }
    };
    
    // Merge with user options
    const options = {
      ...defaultOptions,
      ...this.chartOptions
    };
    
    // Add click handler if specified
    if (this.onDataPointClick) {
      options.onClick = (event, elements) => {
        if (elements.length > 0) {
          const element = elements[0];
          const datasetIndex = element.datasetIndex;
          const index = element.index;
          const dataset = this.data.datasets[datasetIndex];
          const label = this.data.labels[index];
          const value = dataset.data[index];
          
          this.onDataPointClick({
            datasetIndex,
            index,
            dataset,
            label,
            value
          });
        }
      };
    }
    
    // Create chart
    this.chartInstance = new window.Chart(this.canvas, {
      type: this.type,
      data: this.data,
      options
    });
  }

  /**
   * Update chart data
   * @param {Object} data - New chart data
   */
  updateData(data) {
    this.data = data;
    
    if (this.chartInstance) {
      this.chartInstance.data = data;
      this.chartInstance.update();
    }
  }

  /**
   * Update chart options
   * @param {Object} options - New chart options
   */
  updateOptions(options) {
    this.chartOptions = options;
    
    if (this.chartInstance) {
      this.chartInstance.options = {
        ...this.chartInstance.options,
        ...options
      };
      this.chartInstance.update();
    }
  }

  /**
   * Add dataset to chart
   * @param {Object} dataset - Dataset to add
   */
  addDataset(dataset) {
    this.data.datasets.push(dataset);
    
    if (this.chartInstance) {
      this.chartInstance.data.datasets.push(dataset);
      this.chartInstance.update();
    }
  }

  /**
   * Remove dataset from chart
   * @param {number} index - Dataset index to remove
   */
  removeDataset(index) {
    if (index >= 0 && index < this.data.datasets.length) {
      this.data.datasets.splice(index, 1);
      
      if (this.chartInstance) {
        this.chartInstance.data.datasets.splice(index, 1);
        this.chartInstance.update();
      }
    }
  }

  /**
   * Add data point to all datasets
   * @param {string} label - Data point label
   * @param {Array} values - Data point values for each dataset
   */
  addDataPoint(label, values) {
    this.data.labels.push(label);
    
    values.forEach((value, index) => {
      if (index < this.data.datasets.length) {
        this.data.datasets[index].data.push(value);
      }
    });
    
    if (this.chartInstance) {
      this.chartInstance.data.labels.push(label);
      
      values.forEach((value, index) => {
        if (index < this.chartInstance.data.datasets.length) {
          this.chartInstance.data.datasets[index].data.push(value);
        }
      });
      
      this.chartInstance.update();
    }
  }

  /**
   * Remove data point from all datasets
   * @param {number} index - Data point index to remove
   */
  removeDataPoint(index) {
    if (index >= 0 && index < this.data.labels.length) {
      this.data.labels.splice(index, 1);
      
      this.data.datasets.forEach(dataset => {
        dataset.data.splice(index, 1);
      });
      
      if (this.chartInstance) {
        this.chartInstance.data.labels.splice(index, 1);
        
        this.chartInstance.data.datasets.forEach(dataset => {
          dataset.data.splice(index, 1);
        });
        
        this.chartInstance.update();
      }
    }
  }

  /**
   * Resize chart
   */
  resize() {
    if (this.chartInstance) {
      this.chartInstance.resize();
    }
  }

  /**
   * Destroy chart
   */
  destroy() {
    if (this.chartInstance) {
      this.chartInstance.destroy();
      this.chartInstance = null;
    }
  }

  /**
   * Render chart
   * @returns {HTMLElement} - Chart container element
   */
  render() {
    const container = document.createElement('div');
    container.className = `chart-container ${this.className}`;
    container.style.height = `${this.height}px`;
    container.style.position = 'relative';
    
    this.canvas = document.createElement('canvas');
    container.appendChild(this.canvas);
    
    this.element = container;
    
    // Initialize chart (async)
    setTimeout(() => this.initChart(), 0);
    
    return container;
  }
}

export default Chart;
