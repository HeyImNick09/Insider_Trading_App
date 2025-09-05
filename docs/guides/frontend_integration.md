# Frontend Integration Guide

This guide provides instructions for integrating the machine learning components with the frontend UI of the Insider Trading Analysis application.

## Table of Contents

- [Overview](#overview)
- [Dashboard Integration](#dashboard-integration)
- [Prediction Visualization](#prediction-visualization)
- [Anomaly Alerts](#anomaly-alerts)
- [Interactive Components](#interactive-components)
- [Code Examples](#code-examples)

## Overview

The machine learning components of the Insider Trading Analysis application provide powerful prediction and analysis capabilities that can be integrated into the frontend UI to create an engaging and informative user experience. This guide explains how to integrate these components using modern frontend frameworks.

## Dashboard Integration

### Main Dashboard Layout

The main dashboard should include the following ML-powered components:

1. **Prediction Summary**: Overview of recent predictions
2. **Anomaly Alerts**: Notifications of detected anomalies
3. **Model Performance**: Key metrics for active models
4. **Trading Opportunities**: Top opportunities based on predictions

Example layout structure:

```html
<div class="dashboard-container">
  <div class="dashboard-header">
    <h1>Insider Trading Analysis Dashboard</h1>
    <div class="date-selector"><!-- Date range selector --></div>
  </div>
  
  <div class="dashboard-grid">
    <div class="dashboard-card prediction-summary">
      <!-- Prediction summary component -->
    </div>
    
    <div class="dashboard-card anomaly-alerts">
      <!-- Anomaly alerts component -->
    </div>
    
    <div class="dashboard-card model-performance">
      <!-- Model performance metrics -->
    </div>
    
    <div class="dashboard-card trading-opportunities">
      <!-- Trading opportunities based on ML predictions -->
    </div>
  </div>
</div>
```

### Responsive Design

Ensure the dashboard is responsive for different screen sizes:

```css
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  padding: 20px;
}

.dashboard-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  padding: 20px;
  overflow: hidden;
}

@media (max-width: 768px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
```

## Prediction Visualization

### Prediction Gauge Component

Create a reusable prediction gauge component to visualize prediction values:

#### React Example

```jsx
import React from 'react';
import Plot from 'react-plotly.js';

const PredictionGauge = ({ value, confidence, title }) => {
  // Calculate color based on value
  const getColor = (val) => {
    if (val > 0.05) return 'green';
    if (val < -0.05) return 'red';
    return 'orange';
  };
  
  const data = [
    {
      type: 'indicator',
      mode: 'gauge+number',
      value: value * 100, // Convert to percentage
      title: { text: title || 'Price Change Prediction' },
      gauge: {
        axis: { range: [-20, 20] },
        bar: { color: getColor(value) },
        steps: [
          { range: [-20, -5], color: 'rgba(255, 0, 0, 0.2)' },
          { range: [-5, 5], color: 'rgba(255, 165, 0, 0.2)' },
          { range: [5, 20], color: 'rgba(0, 128, 0, 0.2)' }
        ],
        threshold: {
          line: { color: 'black', width: 4 },
          thickness: 0.75,
          value: 0
        }
      }
    }
  ];
  
  const layout = {
    width: 300,
    height: 250,
    margin: { t: 40, r: 25, l: 25, b: 25 },
    paper_bgcolor: 'white',
    font: { size: 12 }
  };
  
  return (
    <div className="prediction-gauge">
      <Plot data={data} layout={layout} config={{ displayModeBar: false }} />
      <div className="confidence-indicator">
        Confidence: {(confidence * 100).toFixed(1)}%
      </div>
    </div>
  );
};

export default PredictionGauge;
```

#### Vue.js Example

```vue
<template>
  <div class="prediction-gauge">
    <div ref="gaugeChart" class="gauge-chart"></div>
    <div class="confidence-indicator">
      Confidence: {{ (confidence * 100).toFixed(1) }}%
    </div>
  </div>
</template>

<script>
import Plotly from 'plotly.js-dist';

export default {
  name: 'PredictionGauge',
  props: {
    value: {
      type: Number,
      required: true
    },
    confidence: {
      type: Number,
      required: true
    },
    title: {
      type: String,
      default: 'Price Change Prediction'
    }
  },
  mounted() {
    this.renderGauge();
  },
  methods: {
    getColor(val) {
      if (val > 0.05) return 'green';
      if (val < -0.05) return 'red';
      return 'orange';
    },
    renderGauge() {
      const data = [
        {
          type: 'indicator',
          mode: 'gauge+number',
          value: this.value * 100, // Convert to percentage
          title: { text: this.title },
          gauge: {
            axis: { range: [-20, 20] },
            bar: { color: this.getColor(this.value) },
            steps: [
              { range: [-20, -5], color: 'rgba(255, 0, 0, 0.2)' },
              { range: [-5, 5], color: 'rgba(255, 165, 0, 0.2)' },
              { range: [5, 20], color: 'rgba(0, 128, 0, 0.2)' }
            ],
            threshold: {
              line: { color: 'black', width: 4 },
              thickness: 0.75,
              value: 0
            }
          }
        }
      ];
      
      const layout = {
        width: 300,
        height: 250,
        margin: { t: 40, r: 25, l: 25, b: 25 },
        paper_bgcolor: 'white',
        font: { size: 12 }
      };
      
      Plotly.newPlot(this.$refs.gaugeChart, data, layout, { displayModeBar: false });
    }
  },
  watch: {
    value() {
      this.renderGauge();
    }
  }
};
</script>
```

### Feature Importance Chart

Create a component to visualize feature importance:

#### React Example

```jsx
import React from 'react';
import Plot from 'react-plotly.js';

const FeatureImportanceChart = ({ features, importances, title }) => {
  // Sort features by importance
  const sortedIndices = importances.map((value, index) => index)
    .sort((a, b) => importances[b] - importances[a]);
  
  const sortedFeatures = sortedIndices.map(i => features[i]);
  const sortedImportances = sortedIndices.map(i => importances[i]);
  
  // Take top 10 features
  const topFeatures = sortedFeatures.slice(0, 10);
  const topImportances = sortedImportances.slice(0, 10);
  
  const data = [
    {
      type: 'bar',
      x: topImportances,
      y: topFeatures,
      orientation: 'h',
      marker: {
        color: 'rgba(58, 71, 80, 0.6)',
        line: {
          color: 'rgba(58, 71, 80, 1.0)',
          width: 1
        }
      }
    }
  ];
  
  const layout = {
    title: title || 'Feature Importance',
    height: 400,
    margin: { l: 150, r: 20, t: 40, b: 30 },
    xaxis: {
      title: 'Importance',
      zeroline: false
    }
  };
  
  return (
    <Plot data={data} layout={layout} config={{ responsive: true }} />
  );
};

export default FeatureImportanceChart;
```

## Anomaly Alerts

### Anomaly Notification Component

Create a component to display anomaly alerts:

#### React Example

```jsx
import React from 'react';
import './AnomalyAlert.css';

const AnomalyAlert = ({ anomalies }) => {
  if (!anomalies || anomalies.length === 0) {
    return (
      <div className="anomaly-container empty">
        <p>No anomalies detected</p>
      </div>
    );
  }
  
  return (
    <div className="anomaly-container">
      <h3>Detected Anomalies</h3>
      <div className="anomaly-list">
        {anomalies.map(anomaly => (
          <div 
            key={anomaly.id} 
            className={`anomaly-item severity-${anomaly.severity}`}
          >
            <div className="anomaly-header">
              <span className="anomaly-title">{anomaly.title}</span>
              <span className="anomaly-severity">{anomaly.severity}</span>
            </div>
            <div className="anomaly-details">
              <p>{anomaly.description}</p>
              <div className="anomaly-meta">
                <span>Ticker: {anomaly.ticker}</span>
                <span>Detected: {new Date(anomaly.detected_at).toLocaleString()}</span>
              </div>
            </div>
            <div className="anomaly-actions">
              <button onClick={() => viewAnomalyDetails(anomaly.id)}>
                View Details
              </button>
              <button onClick={() => markAsReviewed(anomaly.id)}>
                Mark as Reviewed
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const viewAnomalyDetails = (id) => {
  // Navigate to anomaly details page
  window.location.href = `/anomalies/${id}`;
};

const markAsReviewed = async (id) => {
  try {
    const response = await fetch(`/api/v1/anomalies/${id}/review`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      }
    });
    
    if (response.ok) {
      // Update UI or refetch anomalies
    }
  } catch (error) {
    console.error('Error marking anomaly as reviewed:', error);
  }
};

export default AnomalyAlert;
```

#### CSS for Anomaly Alerts

```css
.anomaly-container {
  max-height: 400px;
  overflow-y: auto;
}

.anomaly-container.empty {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100px;
  color: #888;
  font-style: italic;
}

.anomaly-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.anomaly-item {
  border-left: 4px solid #ccc;
  padding: 10px 15px;
  background-color: #f9f9f9;
  border-radius: 0 4px 4px 0;
}

.anomaly-item.severity-high {
  border-left-color: #ff3b30;
}

.anomaly-item.severity-medium {
  border-left-color: #ff9500;
}

.anomaly-item.severity-low {
  border-left-color: #34c759;
}

.anomaly-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.anomaly-title {
  font-weight: bold;
}

.anomaly-severity {
  font-size: 0.8em;
  padding: 2px 6px;
  border-radius: 10px;
  text-transform: uppercase;
}

.severity-high .anomaly-severity {
  background-color: #ff3b30;
  color: white;
}

.severity-medium .anomaly-severity {
  background-color: #ff9500;
  color: white;
}

.severity-low .anomaly-severity {
  background-color: #34c759;
  color: white;
}

.anomaly-details {
  margin-bottom: 10px;
}

.anomaly-meta {
  display: flex;
  gap: 15px;
  font-size: 0.8em;
  color: #666;
}

.anomaly-actions {
  display: flex;
  gap: 10px;
}

.anomaly-actions button {
  padding: 5px 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9em;
}

.anomaly-actions button:first-child {
  background-color: #007aff;
  color: white;
}

.anomaly-actions button:last-child {
  background-color: #e0e0e0;
  color: #333;
}
```

## Interactive Components

### Stock Search with ML Predictions

Create a search component that shows ML predictions for searched stocks:

#### React Example

```jsx
import React, { useState } from 'react';
import PredictionGauge from './PredictionGauge';
import FeatureImportanceChart from './FeatureImportanceChart';

const StockSearch = () => {
  const [ticker, setTicker] = useState('');
  const [timeframe, setTimeframe] = useState('medium');
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState(null);
  
  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!ticker) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/ml/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          ticker,
          timeframe
        })
      });
      
      if (!response.ok) {
        throw new Error(`Error: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.success) {
        setPrediction(data.data);
      } else {
        setError(data.error || 'Failed to get prediction');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="stock-search">
      <form onSubmit={handleSearch}>
        <div className="search-controls">
          <input
            type="text"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="Enter ticker symbol"
            required
          />
          
          <select
            value={timeframe}
            onChange={(e) => setTimeframe(e.target.value)}
          >
            <option value="short">Short-term (1-5 days)</option>
            <option value="medium">Medium-term (5-30 days)</option>
            <option value="long">Long-term (30+ days)</option>
          </select>
          
          <button type="submit" disabled={loading}>
            {loading ? 'Loading...' : 'Get Prediction'}
          </button>
        </div>
      </form>
      
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}
      
      {prediction && (
        <div className="prediction-results">
          <div className="prediction-header">
            <h3>{prediction.ticker} - Prediction Results</h3>
            <span className="model-info">
              Model: {prediction.model_name}
            </span>
          </div>
          
          <div className="prediction-content">
            <div className="prediction-gauge-container">
              <PredictionGauge
                value={prediction.prediction_value}
                confidence={prediction.prediction_probability}
                title={`${timeframe.charAt(0).toUpperCase() + timeframe.slice(1)}-term Prediction`}
              />
            </div>
            
            {prediction.feature_contributions && (
              <div className="feature-importance-container">
                <FeatureImportanceChart
                  features={Object.keys(prediction.feature_contributions)}
                  importances={Object.values(prediction.feature_contributions)}
                  title="Feature Contributions"
                />
              </div>
            )}
          </div>
          
          <div className="prediction-footer">
            <button onClick={() => window.location.href = `/dashboard/predictions/${prediction.prediction_id}`}>
              View Detailed Dashboard
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default StockSearch;
```

## Code Examples

### Fetching and Displaying Model Performance

```javascript
// modelPerformance.js

async function fetchModelPerformance() {
  try {
    const response = await fetch('/api/v1/ml/models?active_only=true', {
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      }
    });
    
    if (!response.ok) {
      throw new Error(`Error: ${response.status}`);
    }
    
    const data = await response.json();
    
    if (data.success) {
      return data.data;
    } else {
      throw new Error(data.error || 'Failed to fetch models');
    }
  } catch (error) {
    console.error('Error fetching model performance:', error);
    throw error;
  }
}

function renderModelPerformance(models) {
  const container = document.getElementById('model-performance-container');
  
  if (!container) return;
  
  // Clear container
  container.innerHTML = '';
  
  // Create table
  const table = document.createElement('table');
  table.className = 'model-performance-table';
  
  // Create header
  const thead = document.createElement('thead');
  thead.innerHTML = `
    <tr>
      <th>Model</th>
      <th>Target</th>
      <th>Timeframe</th>
      <th>Accuracy</th>
      <th>Last Updated</th>
    </tr>
  `;
  table.appendChild(thead);
  
  // Create body
  const tbody = document.createElement('tbody');
  
  models.forEach(model => {
    const tr = document.createElement('tr');
    
    // Format metrics based on model type
    let accuracy = 'N/A';
    if (model.metrics) {
      if (model.model_type === 'regression') {
        accuracy = `R²: ${model.metrics.r2?.toFixed(2) || 'N/A'}`;
      } else {
        accuracy = `${(model.metrics.accuracy * 100)?.toFixed(1) || 'N/A'}%`;
      }
    }
    
    // Format date
    const updated = new Date(model.created_at).toLocaleDateString();
    
    tr.innerHTML = `
      <td>${model.name}</td>
      <td>${model.prediction_target.replace('_', ' ')}</td>
      <td>${model.timeframe}</td>
      <td>${accuracy}</td>
      <td>${updated}</td>
    `;
    
    tbody.appendChild(tr);
  });
  
  table.appendChild(tbody);
  container.appendChild(table);
}

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  try {
    const models = await fetchModelPerformance();
    renderModelPerformance(models);
  } catch (error) {
    // Handle error
    const container = document.getElementById('model-performance-container');
    if (container) {
      container.innerHTML = `<div class="error-message">Failed to load model performance: ${error.message}</div>`;
    }
  }
});
```

### Batch Prediction Component

```jsx
// BatchPredictionComponent.jsx
import React, { useState } from 'react';

const BatchPredictionComponent = () => {
  const [tickers, setTickers] = useState('');
  const [timeframe, setTimeframe] = useState('medium');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!tickers) return;
    
    const tickerList = tickers.split(',').map(t => t.trim().toUpperCase());
    
    if (tickerList.length === 0) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const requests = tickerList.map(ticker => ({
        ticker,
        timeframe
      }));
      
      const response = await fetch('/api/v1/ml/predict/batch', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(requests)
      });
      
      if (!response.ok) {
        throw new Error(`Error: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.success) {
        // Combine ticker list with results
        const combinedResults = tickerList.map((ticker, index) => ({
          ticker,
          prediction: data.data[index]
        }));
        
        setResults(combinedResults);
      } else {
        setError(data.error || 'Failed to get predictions');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="batch-prediction">
      <h2>Batch Prediction</h2>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="tickers">Ticker Symbols (comma-separated)</label>
          <textarea
            id="tickers"
            value={tickers}
            onChange={(e) => setTickers(e.target.value)}
            placeholder="AAPL, MSFT, GOOGL"
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="timeframe">Timeframe</label>
          <select
            id="timeframe"
            value={timeframe}
            onChange={(e) => setTimeframe(e.target.value)}
          >
            <option value="short">Short-term (1-5 days)</option>
            <option value="medium">Medium-term (5-30 days)</option>
            <option value="long">Long-term (30+ days)</option>
          </select>
        </div>
        
        <button type="submit" disabled={loading}>
          {loading ? 'Processing...' : 'Get Predictions'}
        </button>
      </form>
      
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}
      
      {results && (
        <div className="batch-results">
          <h3>Prediction Results</h3>
          
          <table className="results-table">
            <thead>
              <tr>
                <th>Ticker</th>
                <th>Prediction</th>
                <th>Confidence</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {results.map(item => (
                <tr key={item.ticker}>
                  <td>{item.ticker}</td>
                  <td className={getValueClass(item.prediction?.prediction_value)}>
                    {item.prediction ? 
                      `${(item.prediction.prediction_value * 100).toFixed(2)}%` : 
                      'Failed'}
                  </td>
                  <td>
                    {item.prediction ? 
                      `${(item.prediction.prediction_probability * 100).toFixed(0)}%` : 
                      'N/A'}
                  </td>
                  <td>
                    {item.prediction && (
                      <button onClick={() => viewDetails(item.prediction.prediction_id)}>
                        Details
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          
          <button onClick={exportToCsv} className="export-button">
            Export to CSV
          </button>
        </div>
      )}
    </div>
  );
};

// Helper functions
const getValueClass = (value) => {
  if (!value) return '';
  if (value > 0.02) return 'positive';
  if (value < -0.02) return 'negative';
  return 'neutral';
};

const viewDetails = (id) => {
  window.location.href = `/dashboard/predictions/${id}`;
};

const exportToCsv = () => {
  // Implementation for CSV export
};

export default BatchPredictionComponent;
```

These examples provide a foundation for integrating the machine learning components with the frontend UI. Adapt them to your specific frontend framework and design system as needed.
