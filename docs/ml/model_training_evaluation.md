# Machine Learning Model Training and Evaluation Guide

This document provides a comprehensive guide to training and evaluating machine learning models for insider trading analysis in our application.

## Table of Contents

- [Overview](#overview)
- [Feature Engineering](#feature-engineering)
- [Model Training Process](#model-training-process)
- [Model Evaluation](#model-evaluation)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## Overview

Our machine learning pipeline consists of several key components:

1. **Feature Engineering**: Extracting and transforming features from insider trading data
2. **Model Training**: Preparing data, training models, and saving model artifacts
3. **Model Evaluation**: Assessing model performance and validating predictions
4. **Prediction Service**: Using trained models to make predictions

This document focuses on the training and evaluation aspects of the pipeline.

## Feature Engineering

### Available Features

Our feature engineering module extracts the following categories of features:

#### Company-Level Features

| Feature | Description | Type |
|---------|-------------|------|
| `company_market_cap` | Market capitalization | Numeric |
| `company_sector` | Industry sector | Categorical |
| `company_price_volatility` | Stock price volatility | Numeric |
| `company_buy_sell_ratio` | Ratio of buy to sell trades | Numeric |
| `company_trade_frequency` | Frequency of insider trades | Numeric |
| `company_price_to_ma20` | Price relative to 20-day moving average | Numeric |
| `company_price_to_ma50` | Price relative to 50-day moving average | Numeric |
| `company_price_to_ma200` | Price relative to 200-day moving average | Numeric |
| `company_executive_buy_trades` | Number of executive buy trades | Numeric |
| `company_executive_sell_trades` | Number of executive sell trades | Numeric |
| `company_director_buy_trades` | Number of director buy trades | Numeric |
| `company_director_sell_trades` | Number of director sell trades | Numeric |

#### Insider-Level Features

| Feature | Description | Type |
|---------|-------------|------|
| `insider_net_trading_value` | Net value of insider's trades | Numeric |
| `insider_is_officer` | Whether insider is an officer | Boolean |
| `insider_is_director` | Whether insider is a director | Boolean |
| `insider_is_beneficial_owner` | Whether insider is a beneficial owner | Boolean |
| `insider_historical_accuracy` | Historical accuracy of insider's trades | Numeric |
| `insider_avg_trade_value` | Average value of insider's trades | Numeric |
| `insider_trade_frequency` | Frequency of insider's trades | Numeric |
| `insider_unique_companies` | Number of companies insider has traded | Numeric |

#### Trade-Level Features

| Feature | Description | Type |
|---------|-------------|------|
| `transaction_type` | Type of transaction (buy/sell) | Categorical |
| `total_value` | Total value of the trade | Numeric |
| `shares_traded` | Number of shares traded | Numeric |
| `days_to_report` | Days between trade and reporting | Numeric |
| `price_to_52w_high` | Trade price relative to 52-week high | Numeric |
| `price_to_52w_low` | Trade price relative to 52-week low | Numeric |
| `trade_to_holdings_ratio` | Trade size relative to insider's holdings | Numeric |

### Target Variables

The following target variables can be predicted:

| Target | Description | Model Type |
|--------|-------------|------------|
| `price_change` | Percentage price change | Regression |
| `price_direction` | Direction of price movement | Classification |
| `volatility` | Future price volatility | Regression |
| `volume` | Future trading volume | Regression |
| `relative_strength` | Future relative strength vs market | Regression |

### Creating Feature Datasets

To create a feature dataset for training:

```python
from app.ml.feature_engineering import create_feature_dataset
from sqlalchemy.ext.asyncio import AsyncSession

async def prepare_training_data(db: AsyncSession):
    # Define parameters
    start_date = "2022-01-01"
    end_date = "2023-01-01"
    prediction_target = "price_change"
    timeframe = "medium"  # short, medium, or long
    
    # Create dataset
    X, y, feature_names = await create_feature_dataset(
        db=db,
        start_date=start_date,
        end_date=end_date,
        prediction_target=prediction_target,
        timeframe=timeframe,
        min_trade_value=10000.0,
        max_trades=5000
    )
    
    return X, y, feature_names
```

## Model Training Process

### Supported Model Types

Our training pipeline supports the following model types:

#### Regression Models

- Random Forest Regressor
- Gradient Boosting Regressor
- XGBoost Regressor
- Linear Regression
- Support Vector Regressor

#### Classification Models

- Random Forest Classifier
- Gradient Boosting Classifier
- XGBoost Classifier
- Logistic Regression
- Support Vector Classifier

### Training a Model

To train a model using the API:

```python
from app.schemas.ml import TrainingRequest, ModelType, PredictionTarget, Timeframe
from app.ml.model_training import train_model
from sqlalchemy.ext.asyncio import AsyncSession

async def train_new_model(db: AsyncSession):
    # Create training request
    request = TrainingRequest(
        name="RandomForest_Price_Medium",
        description="Random Forest model for predicting price changes over medium timeframe",
        model_type=ModelType.REGRESSION,
        prediction_target=PredictionTarget.PRICE_CHANGE,
        timeframe=Timeframe.MEDIUM,
        start_date="2022-01-01T00:00:00Z",
        end_date="2023-01-01T00:00:00Z",
        min_trade_value=10000.0,
        max_trades=5000,
        test_size=0.2,
        hyperparameters={
            "n_estimators": 100,
            "max_depth": 10,
            "random_state": 42
        }
    )
    
    # Train model
    model_info = await train_model(db, request)
    
    return model_info
```

### Training Process Steps

1. **Data Preparation**:
   - Feature extraction from database
   - Handling missing values
   - Encoding categorical features
   - Feature scaling (if needed)
   - Train/test splitting

2. **Model Training**:
   - Model selection based on type
   - Hyperparameter configuration
   - Training on prepared data
   - Feature importance calculation

3. **Model Persistence**:
   - Saving model artifacts
   - Saving model metadata
   - Saving preprocessing pipeline

### Model Storage Structure

Models are stored in the following directory structure:

```
models/
├── regression/
│   ├── price_change/
│   │   ├── medium/
│   │   │   ├── RandomForest_Price_Medium/
│   │   │   │   ├── model.pkl
│   │   │   │   ├── preprocessor.pkl
│   │   │   │   ├── metadata.json
│   │   │   │   └── feature_importances.json
│   │   │   └── ...
│   │   └── ...
│   └── ...
└── classification/
    ├── price_direction/
    │   ├── short/
    │   │   └── ...
    │   └── ...
    └── ...
```

### Default Hyperparameters

Each model type has default hyperparameters that can be overridden:

#### Random Forest

```python
{
    "n_estimators": 100,
    "max_depth": None,
    "min_samples_split": 2,
    "min_samples_leaf": 1,
    "random_state": 42
}
```

#### Gradient Boosting

```python
{
    "n_estimators": 100,
    "learning_rate": 0.1,
    "max_depth": 3,
    "random_state": 42
}
```

#### XGBoost

```python
{
    "n_estimators": 100,
    "learning_rate": 0.1,
    "max_depth": 6,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "random_state": 42
}
```

#### Linear/Logistic

```python
{
    "C": 1.0,
    "random_state": 42
}
```

#### SVM

```python
{
    "C": 1.0,
    "kernel": "rbf",
    "gamma": "scale",
    "random_state": 42
}
```

## Model Evaluation

### Evaluation Metrics

#### Regression Metrics

- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)
- Mean Absolute Error (MAE)
- R-squared (R²)

#### Classification Metrics

- Accuracy
- Precision
- Recall
- F1 Score
- ROC AUC

### Cross-Validation

Cross-validation is performed to ensure model robustness:

```python
from app.ml.model_evaluation import cross_validate_model
from app.schemas.ml import ModelInfo

def perform_cross_validation(model_info: ModelInfo):
    # Perform cross-validation with 5 folds
    cv_results = cross_validate_model(
        model_info=model_info,
        cv_folds=5,
        random_state=42
    )
    
    return cv_results
```

### Evaluation Plots

The evaluation module can generate the following plots:

#### Regression Models

- Actual vs. Predicted Values
- Residual Plot
- Feature Importance
- Learning Curve

#### Classification Models

- Confusion Matrix
- ROC Curve
- Precision-Recall Curve
- Feature Importance
- Learning Curve

### Evaluating on New Data

To evaluate a model on new data:

```python
from app.ml.model_evaluation import evaluate_model
from app.schemas.ml import ModelInfo, EvaluationRequest
from sqlalchemy.ext.asyncio import AsyncSession

async def evaluate_on_new_data(db: AsyncSession, model_info: ModelInfo):
    # Create evaluation request
    request = EvaluationRequest(
        model_id=model_info.id,
        start_date="2023-01-01T00:00:00Z",
        end_date="2023-06-01T00:00:00Z"
    )
    
    # Evaluate model
    evaluation_results = await evaluate_model(db, request)
    
    return evaluation_results
```

### Validation Against Historical Data

The evaluation module can validate predictions against historical data:

```python
from app.ml.model_evaluation import validate_predictions
from app.schemas.ml import ModelInfo
import pandas as pd

def validate_historical_predictions(model_info: ModelInfo, predictions: pd.DataFrame, actuals: pd.DataFrame):
    # Validate predictions
    validation_results = validate_predictions(
        model_info=model_info,
        predictions=predictions,
        actuals=actuals,
        confidence_threshold=0.8
    )
    
    return validation_results
```

## Best Practices

### Feature Selection

1. **Correlation Analysis**: Remove highly correlated features
2. **Feature Importance**: Focus on features with high importance
3. **Domain Knowledge**: Include features based on financial domain expertise

### Model Selection

1. **Regression vs. Classification**: Choose based on prediction target
2. **Model Complexity**: Start with simpler models and increase complexity if needed
3. **Ensemble Methods**: Consider ensemble methods for improved performance

### Hyperparameter Tuning

1. **Grid Search**: Systematically search hyperparameter space
2. **Random Search**: Efficient for high-dimensional hyperparameter spaces
3. **Bayesian Optimization**: Advanced method for hyperparameter optimization

### Evaluation Strategy

1. **Time-Based Validation**: Use forward-chaining cross-validation for time series data
2. **Multiple Metrics**: Consider multiple metrics for comprehensive evaluation
3. **Baseline Models**: Compare against simple baseline models

## Troubleshooting

### Common Issues

#### Data Quality Issues

- **Missing Values**: Check for and handle missing values in features
- **Outliers**: Identify and handle outliers that may affect model performance
- **Class Imbalance**: Use techniques like SMOTE for imbalanced classification problems

#### Training Issues

- **Overfitting**: Reduce model complexity, increase regularization, or get more data
- **Underfitting**: Increase model complexity or add more relevant features
- **Convergence Problems**: Adjust learning rate or optimization parameters

#### Evaluation Issues

- **Poor Generalization**: Use cross-validation and test on unseen data
- **Metric Selection**: Choose appropriate metrics for the problem
- **Threshold Selection**: Adjust classification thresholds based on business needs

### Debugging Tips

1. **Logging**: Check logs for warnings or errors during training
2. **Visualization**: Visualize data distributions and model predictions
3. **Incremental Testing**: Test with small subsets of data before full training
4. **Feature Analysis**: Analyze feature distributions and correlations
