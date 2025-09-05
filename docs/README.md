# Insider Trading Analysis Application Documentation

## Overview

This documentation provides comprehensive information about the Insider Trading Analysis application, focusing on the machine learning components for anomaly detection and market movement prediction.

## Table of Contents

### API Documentation

- [ML Endpoints Reference](api/ml_endpoints.md) - Complete reference for all machine learning API endpoints
- [Prediction API Examples](api/prediction_examples.md) - Code examples for using the prediction API
- [Dashboard Documentation](api/dashboard_documentation.md) - Guide to interactive visualization dashboards

### Machine Learning

- [Model Training & Evaluation](ml/model_training_evaluation.md) - Guide to training and evaluating ML models
- [Feature Engineering](ml/feature_engineering.md) - Documentation of available features and engineering process

### System Architecture

- [Database Schema](architecture/database_schema.md)
- [API Structure](architecture/api_structure.md)
- [Authentication](architecture/authentication.md)

### User Guides

- [Getting Started](guides/getting_started.md)
- [Making Predictions](guides/making_predictions.md)
- [Interpreting Results](guides/interpreting_results.md)

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/insider-trading-app.git

# Install dependencies
cd insider-trading-app
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the application
uvicorn app.main:app --reload
```

### Basic Usage

1. **Train a model**:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/ml/models/train" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "RandomForest_Price_Medium",
       "model_type": "regression",
       "prediction_target": "price_change",
       "timeframe": "medium"
     }'
   ```

2. **Make a prediction**:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/ml/predict" \
     -H "Content-Type: application/json" \
     -d '{
       "ticker": "AAPL",
       "timeframe": "medium"
     }'
   ```

3. **View the dashboard**:
   ```
   http://localhost:8000/dashboard
   ```

## Support

For questions or support, please contact the development team at support@insidertrading.app or open an issue on GitHub.

## Contributing

Please see [CONTRIBUTING.md](../CONTRIBUTING.md) for details on how to contribute to this project.
