# Dashboard Visualization Documentation

This document provides comprehensive documentation for the visualization dashboards in the Insider Trading Analysis application.

## Table of Contents

- [Overview](#overview)
- [Dashboard Types](#dashboard-types)
- [Prediction Dashboards](#prediction-dashboards)
- [Model Performance Dashboards](#model-performance-dashboards)
- [Anomaly Detection Dashboards](#anomaly-detection-dashboards)
- [Custom Dashboard Integration](#custom-dashboard-integration)
- [Technical Implementation](#technical-implementation)

## Overview

The application provides interactive dashboards for visualizing predictions, model performance, and anomaly detection results. All dashboards are built using Plotly.js and can be embedded in web applications or exported as standalone HTML files.

### Key Features

- Interactive visualizations with hover tooltips
- Responsive design for different screen sizes
- Drill-down capabilities for detailed analysis
- Export options (PNG, SVG, CSV)
- Customizable color schemes and layouts

## Dashboard Types

### Prediction Dashboards

Prediction dashboards visualize the results of machine learning model predictions for insider trading data.

#### Prediction Gauge Dashboard

![Prediction Gauge Dashboard](../images/prediction_gauge_dashboard.png)

**Endpoint:** `POST /api/v1/ml/predict/dashboard`

**Description:** Shows a prediction gauge with confidence level and key contributing factors.

**Components:**
1. **Prediction Gauge**: Visual representation of predicted price change
2. **Confidence Meter**: Indicator of prediction confidence
3. **Feature Contribution Chart**: Bar chart showing top contributing features
4. **Historical Accuracy**: Line chart showing model's historical accuracy
5. **Similar Trades Table**: Table of similar historical trades and their outcomes

**Example Response:**

```json
{
  "success": true,
  "data": {
    "prediction": {
      "prediction_id": "550e8400-e29b-41d4-a716-446655441111",
      "model_id": "550e8400-e29b-41d4-a716-446655440000",
      "model_name": "RandomForest_Price_Medium",
      "prediction_value": 0.0325,
      "prediction_probability": 0.85
    },
    "gauge": {
      "data": [...],
      "layout": {...}
    },
    "feature_importance": {
      "data": [...],
      "layout": {...}
    },
    "contributions": {
      "data": [...],
      "layout": {...}
    },
    "historical_accuracy": {
      "data": [...],
      "layout": {...}
    }
  }
}
```

#### Batch Prediction Dashboard

![Batch Prediction Dashboard](../images/batch_prediction_dashboard.png)

**Endpoint:** `POST /api/v1/ml/predict/batch/dashboard`

**Description:** Visualizes multiple predictions in a single dashboard.

**Components:**
1. **Prediction Heatmap**: Color-coded grid of predictions
2. **Prediction Distribution**: Histogram of prediction values
3. **Top Opportunities**: Highest positive predictions
4. **Warning Signals**: Highest negative predictions
5. **Confidence Distribution**: Scatter plot of prediction values vs. confidence

### Model Performance Dashboards

Model performance dashboards visualize the evaluation metrics and performance characteristics of trained models.

#### Model Evaluation Dashboard

![Model Evaluation Dashboard](../images/model_evaluation_dashboard.png)

**Endpoint:** `GET /api/v1/ml/models/{model_id}/dashboard`

**Description:** Comprehensive dashboard for model evaluation metrics.

**Components:**
1. **Metrics Summary**: Key performance metrics table
2. **Feature Importance**: Bar chart of feature importance
3. **Prediction vs. Actual**: Scatter plot of predicted vs. actual values
4. **Residual Plot**: Distribution of prediction errors
5. **Cross-Validation Results**: Box plot of cross-validation scores

**Example Response:**

```json
{
  "success": true,
  "data": {
    "metrics_table": {
      "data": [...],
      "layout": {...}
    },
    "feature_importance": {
      "data": [...],
      "layout": {...}
    },
    "prediction_vs_actual": {
      "data": [...],
      "layout": {...}
    },
    "residual_plot": {
      "data": [...],
      "layout": {...}
    },
    "cross_validation": {
      "data": [...],
      "layout": {...}
    }
  }
}
```

#### Model Comparison Dashboard

![Model Comparison Dashboard](../images/model_comparison_dashboard.png)

**Endpoint:** `GET /api/v1/ml/models/compare`

**Description:** Side-by-side comparison of multiple models.

**Components:**
1. **Metrics Comparison**: Bar chart comparing key metrics
2. **ROC Curve Comparison**: Multiple ROC curves on one plot
3. **Learning Curves**: Training and validation scores vs. training examples
4. **Feature Importance Comparison**: Heatmap of feature importance across models
5. **Prediction Distribution**: Box plots of prediction distributions

## Anomaly Detection Dashboards

Anomaly detection dashboards visualize unusual trading patterns and anomalies detected in insider trading data.

#### Anomaly Overview Dashboard

![Anomaly Overview Dashboard](../images/anomaly_overview_dashboard.png)

**Endpoint:** `GET /api/v1/anomalies/dashboard`

**Description:** Overview of detected anomalies across different dimensions.

**Components:**
1. **Anomaly Timeline**: Time series of anomaly counts
2. **Anomaly by Type**: Distribution of anomaly types
3. **Anomaly by Sector**: Heatmap of anomalies by sector
4. **Top Anomalous Companies**: Bar chart of companies with most anomalies
5. **Anomaly Severity Distribution**: Histogram of anomaly severity scores

#### Trade Anomaly Dashboard

![Trade Anomaly Dashboard](../images/trade_anomaly_dashboard.png)

**Endpoint:** `GET /api/v1/anomalies/{anomaly_id}/dashboard`

**Description:** Detailed view of a specific anomaly.

**Components:**
1. **Anomaly Details**: Key metrics and description
2. **Historical Context**: Time series with anomaly highlighted
3. **Similar Anomalies**: Table of similar historical anomalies
4. **Contributing Factors**: Bar chart of factors contributing to anomaly score
5. **Peer Comparison**: Comparison with peer group trades

## Custom Dashboard Integration

### Embedding Dashboards

Dashboards can be embedded in web applications using the Plotly.js library:

```html
<div id="dashboard-container" style="width:100%; height:600px;"></div>

<script>
  // Fetch dashboard data from API
  fetch('https://api.insidertrading.app/api/v1/ml/predict/dashboard', {
    method: 'POST',
    headers: {
      'Authorization': 'Bearer YOUR_API_KEY',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      ticker: 'AAPL',
      timeframe: 'medium'
    })
  })
  .then(response => response.json())
  .then(result => {
    if (result.success) {
      const dashboard = result.data;
      
      // Render gauge chart
      Plotly.newPlot('dashboard-container', dashboard.gauge.data, dashboard.gauge.layout);
      
      // Add other components as needed
      // Plotly.newPlot('feature-importance-container', dashboard.feature_importance.data, dashboard.feature_importance.layout);
    }
  });
</script>
```

### Customizing Dashboards

Dashboards can be customized using the Plotly.js API:

```javascript
// Customize layout
const customLayout = {
  ...dashboard.gauge.layout,
  title: 'Custom Dashboard Title',
  paper_bgcolor: '#f8f9fa',
  plot_bgcolor: '#f8f9fa',
  font: {
    family: 'Arial, sans-serif',
    size: 12,
    color: '#333'
  }
};

// Customize data
const customData = dashboard.gauge.data.map(trace => ({
  ...trace,
  marker: {
    ...trace.marker,
    color: 'rgba(50, 171, 96, 0.7)'
  }
}));

// Render customized chart
Plotly.newPlot('dashboard-container', customData, customLayout);
```

### Dashboard Export

Dashboards can be exported in various formats:

```javascript
// Export as PNG
const dashboardDiv = document.getElementById('dashboard-container');
Plotly.downloadImage(dashboardDiv, {
  format: 'png',
  width: 1200,
  height: 800,
  filename: 'prediction_dashboard'
});

// Export as SVG
Plotly.downloadImage(dashboardDiv, {
  format: 'svg',
  width: 1200,
  height: 800,
  filename: 'prediction_dashboard'
});
```

## Technical Implementation

### Dashboard Components

Each dashboard is composed of multiple Plotly.js figures, combined into a single response:

```python
from app.ml.visualization import create_gauge_chart, create_feature_importance_chart
from app.schemas.ml import PredictionResult

def create_prediction_dashboard(prediction: PredictionResult):
    """Create a prediction dashboard with multiple visualizations"""
    
    # Create gauge chart
    gauge_chart = create_gauge_chart(
        value=prediction.prediction_value,
        min_value=-0.2,
        max_value=0.2,
        threshold=0.05
    )
    
    # Create feature importance chart
    feature_chart = create_feature_importance_chart(
        feature_importances=prediction.feature_contributions,
        top_n=10
    )
    
    # Return combined dashboard
    return {
        "prediction": prediction.dict(),
        "gauge": gauge_chart.to_plotly_json(),
        "feature_importance": feature_chart.to_plotly_json()
    }
```

### Dashboard Layout Options

The following layout options are available for all dashboards:

#### Theme Options

- `light`: Light theme with white background (default)
- `dark`: Dark theme with dark background
- `corporate`: Corporate theme with blue accents
- `minimal`: Minimal theme with reduced visual elements

#### Color Schemes

- `default`: Blue-green color scheme (default)
- `diverging`: Red-blue diverging color scheme
- `sequential`: Sequential blue color scheme
- `categorical`: Categorical color scheme for discrete data

#### Layout Sizes

- `small`: 600x400 pixels
- `medium`: 800x600 pixels (default)
- `large`: 1200x800 pixels
- `full`: 100% width and height

### Dashboard API Parameters

All dashboard endpoints accept the following common parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `theme` | string | Dashboard theme (optional) |
| `color_scheme` | string | Color scheme (optional) |
| `size` | string | Layout size (optional) |
| `title` | string | Custom dashboard title (optional) |
| `show_logo` | boolean | Whether to show application logo (optional) |
| `interactive` | boolean | Whether to enable interactive features (optional) |

Example request with dashboard parameters:

```json
{
  "ticker": "AAPL",
  "timeframe": "medium",
  "theme": "dark",
  "color_scheme": "diverging",
  "size": "large",
  "title": "Apple Inc. Price Prediction",
  "show_logo": true,
  "interactive": true
}
```

## Best Practices

1. **Mobile Responsiveness**: Test dashboards on different screen sizes
2. **Performance Optimization**: Limit the number of data points for better performance
3. **Accessibility**: Use color schemes that are accessible to colorblind users
4. **Interactivity**: Add tooltips and hover effects for better user experience
5. **Context**: Include reference points and benchmarks for better interpretation
6. **Consistency**: Use consistent color schemes and layouts across dashboards
