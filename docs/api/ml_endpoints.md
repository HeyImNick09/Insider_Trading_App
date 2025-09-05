# Machine Learning API Documentation

This document provides comprehensive documentation for the machine learning endpoints in the Insider Trading Analysis application.

## Table of Contents

- [Overview](#overview)
- [Model Training](#model-training)
- [Model Management](#model-management)
- [Predictions](#predictions)
- [Model Evaluation](#model-evaluation)
- [Visualization](#visualization)

## Overview

The machine learning API provides endpoints for training models, making predictions, evaluating model performance, and visualizing results. All endpoints are prefixed with `/api/v1/ml`.

### Authentication

All API endpoints require authentication. Include your API key in the request header:

```
Authorization: Bearer YOUR_API_KEY
```

### Response Format

All responses are in JSON format and include:

- `success`: Boolean indicating if the request was successful
- `data`: The response data (if successful)
- `error`: Error message (if unsuccessful)

## Model Training

### Train a New Model

```
POST /api/v1/ml/models/train
```

Trains a new machine learning model based on the provided parameters.

#### Request Body

```json
{
  "name": "RandomForest_Price_Medium",
  "description": "Random Forest model for predicting price changes over medium timeframe",
  "model_type": "regression",
  "prediction_target": "price_change",
  "timeframe": "medium",
  "start_date": "2022-01-01T00:00:00Z",
  "end_date": "2023-01-01T00:00:00Z",
  "min_trade_value": 10000.0,
  "max_trades": 5000,
  "test_size": 0.2,
  "hyperparameters": {
    "n_estimators": 100,
    "max_depth": 10,
    "random_state": 42
  }
}
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Name of the model |
| `description` | string | Description of the model (optional) |
| `model_type` | string | Type of model: `regression` or `classification` |
| `prediction_target` | string | Target variable: `price_change`, `price_direction`, `volatility`, `volume`, or `relative_strength` |
| `timeframe` | string | Prediction timeframe: `short` (1-5 days), `medium` (5-30 days), or `long` (30+ days) |
| `start_date` | string | Start date for training data (ISO format) |
| `end_date` | string | End date for training data (ISO format) |
| `min_trade_value` | number | Minimum trade value to include (optional) |
| `max_trades` | integer | Maximum number of trades to include (optional) |
| `test_size` | number | Proportion of data to use for testing (optional) |
| `hyperparameters` | object | Model-specific hyperparameters (optional) |

#### Response

```json
{
  "success": true,
  "data": {
    "model_info": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "RandomForest_Price_Medium",
      "description": "Random Forest model for predicting price changes over medium timeframe",
      "model_type": "regression",
      "prediction_target": "price_change",
      "timeframe": "medium",
      "features": ["company_market_cap", "insider_net_trading_value", "..."],
      "feature_importances": [
        {"feature": "insider_net_trading_value", "importance": 0.15},
        {"feature": "company_buy_sell_ratio", "importance": 0.12}
      ],
      "metrics": {
        "mse": 0.0025,
        "rmse": 0.05,
        "mae": 0.04,
        "r2": 0.75
      },
      "created_at": "2023-06-15T10:30:00Z",
      "version": "1.0.0",
      "is_active": true
    },
    "training_time": 45.2,
    "samples_count": 3500,
    "feature_count": 42,
    "test_metrics": {
      "mse": 0.0025,
      "rmse": 0.05,
      "mae": 0.04,
      "r2": 0.75
    },
    "hyperparameters": {
      "n_estimators": 100,
      "max_depth": 10,
      "random_state": 42
    },
    "is_deployed": true
  }
}
```

## Model Management

### List Models

```
GET /api/v1/ml/models
```

Lists available models with optional filtering.

#### Query Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `timeframe` | string | Filter by timeframe: `short`, `medium`, or `long` (optional) |
| `prediction_target` | string | Filter by prediction target (optional) |
| `active_only` | boolean | Only include active models (default: true) |

#### Response

```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "RandomForest_Price_Medium",
      "description": "Random Forest model for predicting price changes over medium timeframe",
      "model_type": "regression",
      "prediction_target": "price_change",
      "timeframe": "medium",
      "created_at": "2023-06-15T10:30:00Z",
      "version": "1.0.0",
      "is_active": true
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "name": "XGBoost_Direction_Short",
      "description": "XGBoost model for predicting price direction over short timeframe",
      "model_type": "classification",
      "prediction_target": "price_direction",
      "timeframe": "short",
      "created_at": "2023-06-10T14:20:00Z",
      "version": "1.0.0",
      "is_active": true
    }
  ]
}
```

### Get Model Details

```
GET /api/v1/ml/models/{model_id}
```

Gets detailed information about a specific model.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_id` | string | ID of the model |

#### Response

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "RandomForest_Price_Medium",
    "description": "Random Forest model for predicting price changes over medium timeframe",
    "model_type": "regression",
    "prediction_target": "price_change",
    "timeframe": "medium",
    "features": ["company_market_cap", "insider_net_trading_value", "..."],
    "feature_importances": [
      {"feature": "insider_net_trading_value", "importance": 0.15},
      {"feature": "company_buy_sell_ratio", "importance": 0.12}
    ],
    "metrics": {
      "mse": 0.0025,
      "rmse": 0.05,
      "mae": 0.04,
      "r2": 0.75
    },
    "created_at": "2023-06-15T10:30:00Z",
    "version": "1.0.0",
    "is_active": true
  }
}
```

## Predictions

### Make a Prediction

```
POST /api/v1/ml/predict
```

Makes a prediction using a trained model.

#### Request Body

```json
{
  "trade_id": 12345,
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "timeframe": "medium"
}
```

OR

```json
{
  "company_id": 67890,
  "timeframe": "medium"
}
```

OR

```json
{
  "ticker": "AAPL",
  "timeframe": "medium"
}
```

OR

```json
{
  "features": {
    "company_market_cap": 2000000000,
    "insider_net_trading_value": 500000,
    "company_buy_sell_ratio": 2.5,
    "..."
  },
  "timeframe": "medium"
}
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `trade_id` | integer | ID of the insider trade to predict for (optional) |
| `company_id` | integer | ID of the company to predict for (optional) |
| `ticker` | string | Ticker symbol of the company to predict for (optional) |
| `model_id` | string | ID of the model to use (optional) |
| `timeframe` | string | Prediction timeframe (optional) |
| `features` | object | Custom features for prediction (optional) |

**Note:** You must provide one of: `trade_id`, `company_id`, `ticker`, or `features`.

#### Response

```json
{
  "success": true,
  "data": {
    "prediction_id": "550e8400-e29b-41d4-a716-446655441111",
    "model_id": "550e8400-e29b-41d4-a716-446655440000",
    "model_name": "RandomForest_Price_Medium",
    "model_version": "1.0.0",
    "trade_id": 12345,
    "company_id": 67890,
    "ticker": "AAPL",
    "prediction_target": "price_change",
    "timeframe": "medium",
    "prediction_value": 0.0325,
    "prediction_probability": 0.85,
    "feature_contributions": {
      "insider_net_trading_value": 0.45,
      "company_buy_sell_ratio": 0.25,
      "..."
    },
    "created_at": "2023-06-20T15:45:00Z"
  }
}
```

### Batch Predictions

```
POST /api/v1/ml/predict/batch
```

Makes multiple predictions in a single request.

#### Request Body

```json
[
  {
    "trade_id": 12345,
    "model_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  {
    "company_id": 67890,
    "timeframe": "short"
  },
  {
    "ticker": "MSFT",
    "timeframe": "long"
  }
]
```

#### Response

```json
{
  "success": true,
  "data": [
    {
      "prediction_id": "550e8400-e29b-41d4-a716-446655441111",
      "model_id": "550e8400-e29b-41d4-a716-446655440000",
      "model_name": "RandomForest_Price_Medium",
      "prediction_value": 0.0325,
      "..."
    },
    {
      "prediction_id": "550e8400-e29b-41d4-a716-446655441112",
      "model_id": "550e8400-e29b-41d4-a716-446655440002",
      "model_name": "RandomForest_Price_Short",
      "prediction_value": 0.0125,
      "..."
    },
    {
      "prediction_id": "550e8400-e29b-41d4-a716-446655441113",
      "model_id": "550e8400-e29b-41d4-a716-446655440003",
      "model_name": "RandomForest_Price_Long",
      "prediction_value": 0.0725,
      "..."
    }
  ]
}
```

### Get Prediction Dashboard

```
POST /api/v1/ml/predict/dashboard
```

Gets a prediction dashboard with visualizations.

#### Request Body

Same as the prediction endpoint.

#### Response

```json
{
  "success": true,
  "data": {
    "prediction": {
      "prediction_id": "550e8400-e29b-41d4-a716-446655441111",
      "model_id": "550e8400-e29b-41d4-a716-446655440000",
      "model_name": "RandomForest_Price_Medium",
      "prediction_value": 0.0325,
      "..."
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
    }
  }
}
```

## Model Evaluation

### Evaluate Model

```
GET /api/v1/ml/models/{model_id}/evaluate
```

Evaluates a model's performance on recent data.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_id` | string | ID of the model |

#### Query Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `start_date` | string | Start date for evaluation data (ISO format, optional) |
| `end_date` | string | End date for evaluation data (ISO format, optional) |
| `cv_folds` | integer | Number of cross-validation folds (default: 5) |

#### Response

```json
{
  "success": true,
  "data": {
    "model_id": "550e8400-e29b-41d4-a716-446655440000",
    "model_name": "RandomForest_Price_Medium",
    "model_type": "regression",
    "prediction_target": "price_change",
    "timeframe": "medium",
    "evaluation_date": "2023-06-20T16:00:00Z",
    "start_date": "2023-01-01T00:00:00Z",
    "end_date": "2023-06-01T00:00:00Z",
    "samples_count": 1200,
    "metrics": {
      "mse": 0.0028,
      "rmse": 0.053,
      "mae": 0.042,
      "r2": 0.73,
      "cv_r2_mean": 0.72,
      "cv_r2_std": 0.03
    },
    "plot_files": {
      "feature_importance": "/plots/550e8400-e29b-41d4-a716-446655440000/feature_importance.png",
      "predictions": "/plots/550e8400-e29b-41d4-a716-446655440000/predictions.png"
    }
  }
}
```

### Get Model Dashboard

```
GET /api/v1/ml/models/{model_id}/dashboard
```

Gets a performance dashboard for a model.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_id` | string | ID of the model |

#### Response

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
    "cross_validation": {
      "data": [...],
      "layout": {...}
    }
  }
}
```

## Visualization

### Get Feature Importance Chart

```
GET /api/v1/ml/models/{model_id}/feature-importance
```

Gets a feature importance chart for a model.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_id` | string | ID of the model |

#### Query Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `top_n` | integer | Number of top features to show (default: 15) |

#### Response

```json
{
  "success": true,
  "data": {
    "data": [...],
    "layout": {...}
  }
}
```

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid or missing API key |
| 404 | Not Found - Model or resource not found |
| 500 | Internal Server Error - Something went wrong on the server |

## Rate Limits

- 100 requests per minute for prediction endpoints
- 10 requests per minute for training endpoints
- 50 requests per minute for all other endpoints
