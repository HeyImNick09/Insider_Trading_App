# Prediction API Usage Examples

This document provides practical examples of using the machine learning prediction API for insider trading analysis.

## Basic Prediction Examples

### 1. Predict Price Change for a Specific Trade

#### Request

```bash
curl -X POST "https://api.insidertrading.app/api/v1/ml/predict" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "trade_id": 12345,
    "timeframe": "medium"
  }'
```

#### Python Example

```python
import requests
import json

url = "https://api.insidertrading.app/api/v1/ml/predict"
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}
data = {
    "trade_id": 12345,
    "timeframe": "medium"
}

response = requests.post(url, headers=headers, json=data)
result = response.json()

if result["success"]:
    prediction = result["data"]
    print(f"Predicted price change: {prediction['prediction_value'] * 100:.2f}%")
    print(f"Confidence: {prediction['prediction_probability']:.2f}")
else:
    print(f"Error: {result['error']}")
```

### 2. Predict Price Movement for a Company by Ticker

#### Request

```bash
curl -X POST "https://api.insidertrading.app/api/v1/ml/predict" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "timeframe": "short",
    "model_id": "550e8400-e29b-41d4-a716-446655440002"
  }'
```

#### JavaScript Example

```javascript
const axios = require('axios');

const url = 'https://api.insidertrading.app/api/v1/ml/predict';
const headers = {
  'Authorization': 'Bearer YOUR_API_KEY',
  'Content-Type': 'application/json'
};
const data = {
  ticker: 'AAPL',
  timeframe: 'short',
  model_id: '550e8400-e29b-41d4-a716-446655440002'
};

axios.post(url, data, { headers })
  .then(response => {
    const result = response.data;
    if (result.success) {
      const prediction = result.data;
      console.log(`Predicted price change: ${(prediction.prediction_value * 100).toFixed(2)}%`);
      console.log(`Confidence: ${prediction.prediction_probability.toFixed(2)}`);
    } else {
      console.error(`Error: ${result.error}`);
    }
  })
  .catch(error => {
    console.error('API request failed:', error);
  });
```

### 3. Batch Predictions for Multiple Companies

#### Request

```bash
curl -X POST "https://api.insidertrading.app/api/v1/ml/predict/batch" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "ticker": "AAPL",
      "timeframe": "medium"
    },
    {
      "ticker": "MSFT",
      "timeframe": "medium"
    },
    {
      "ticker": "GOOGL",
      "timeframe": "medium"
    }
  ]'
```

#### Python Example

```python
import requests
import json

url = "https://api.insidertrading.app/api/v1/ml/predict/batch"
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}
data = [
    {"ticker": "AAPL", "timeframe": "medium"},
    {"ticker": "MSFT", "timeframe": "medium"},
    {"ticker": "GOOGL", "timeframe": "medium"}
]

response = requests.post(url, headers=headers, json=data)
result = response.json()

if result["success"]:
    predictions = result["data"]
    for i, prediction in enumerate(predictions):
        ticker = data[i]["ticker"]
        if prediction:
            print(f"{ticker}: {prediction['prediction_value'] * 100:.2f}%")
        else:
            print(f"{ticker}: Prediction failed")
else:
    print(f"Error: {result['error']}")
```

## Advanced Usage Examples

### 1. Get Prediction with Dashboard Visualization

#### Request

```bash
curl -X POST "https://api.insidertrading.app/api/v1/ml/predict/dashboard" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "timeframe": "medium"
  }'
```

#### JavaScript Example with Plotly Visualization

```javascript
const axios = require('axios');
const Plotly = require('plotly.js');

const url = 'https://api.insidertrading.app/api/v1/ml/predict/dashboard';
const headers = {
  'Authorization': 'Bearer YOUR_API_KEY',
  'Content-Type': 'application/json'
};
const data = {
  ticker: 'AAPL',
  timeframe: 'medium'
};

axios.post(url, data, { headers })
  .then(response => {
    const result = response.data;
    if (result.success) {
      const dashboard = result.data;
      
      // Display prediction value
      console.log(`Prediction: ${(dashboard.prediction.prediction_value * 100).toFixed(2)}%`);
      
      // Render gauge chart
      Plotly.newPlot('gauge-container', dashboard.gauge.data, dashboard.gauge.layout);
      
      // Render feature importance chart
      Plotly.newPlot('feature-importance-container', dashboard.feature_importance.data, dashboard.feature_importance.layout);
      
      // Render feature contributions chart if available
      if (dashboard.contributions) {
        Plotly.newPlot('contributions-container', dashboard.contributions.data, dashboard.contributions.layout);
      }
    } else {
      console.error(`Error: ${result.error}`);
    }
  })
  .catch(error => {
    console.error('API request failed:', error);
  });
```

### 2. Custom Feature Prediction

#### Request

```bash
curl -X POST "https://api.insidertrading.app/api/v1/ml/predict" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "features": {
      "company_market_cap": 2000000000,
      "company_sector": "Technology",
      "insider_net_trading_value": 500000,
      "company_buy_sell_ratio": 2.5,
      "insider_is_officer": true,
      "company_price_volatility": 0.15,
      "total_value": 250000,
      "insider_historical_accuracy": 0.65,
      "company_trade_frequency": 0.8,
      "insider_unique_companies": 1,
      "transaction_type": "buy",
      "company_price_to_ma20": 1.05,
      "company_executive_buy_trades": 3,
      "insider_avg_trade_value": 200000,
      "shares_traded": 5000
    },
    "timeframe": "medium"
  }'
```

#### Python Example

```python
import requests
import json

url = "https://api.insidertrading.app/api/v1/ml/predict"
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}
data = {
    "features": {
        "company_market_cap": 2000000000,
        "company_sector": "Technology",
        "insider_net_trading_value": 500000,
        "company_buy_sell_ratio": 2.5,
        "insider_is_officer": True,
        "company_price_volatility": 0.15,
        "total_value": 250000,
        "insider_historical_accuracy": 0.65,
        "company_trade_frequency": 0.8,
        "insider_unique_companies": 1,
        "transaction_type": "buy",
        "company_price_to_ma20": 1.05,
        "company_executive_buy_trades": 3,
        "insider_avg_trade_value": 200000,
        "shares_traded": 5000
    },
    "timeframe": "medium"
}

response = requests.post(url, headers=headers, json=data)
result = response.json()

if result["success"]:
    prediction = result["data"]
    print(f"Predicted price change: {prediction['prediction_value'] * 100:.2f}%")
    print(f"Confidence: {prediction['prediction_probability']:.2f}")
    
    # Print feature contributions if available
    if "feature_contributions" in prediction:
        print("\nFeature Contributions:")
        contributions = prediction["feature_contributions"]
        sorted_contributions = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)
        for feature, contribution in sorted_contributions[:5]:
            print(f"  {feature}: {contribution:.4f}")
else:
    print(f"Error: {result['error']}")
```

## Integration Examples

### 1. Real-time Prediction on New Insider Trades

This example shows how to set up a webhook that automatically makes predictions when new insider trades are detected.

```python
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.ml import PredictionRequest
from app.ml.prediction_service import make_prediction
import logging

app = FastAPI()
logger = logging.getLogger(__name__)

@app.post("/webhooks/new-insider-trade")
async def process_new_trade(
    trade_data: dict,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Process a new insider trade and make predictions"""
    try:
        # Extract trade ID from webhook payload
        trade_id = trade_data.get("trade_id")
        if not trade_id:
            raise HTTPException(status_code=400, detail="Missing trade_id in payload")
        
        # Queue prediction tasks in the background
        background_tasks.add_task(predict_for_trade, trade_id, db)
        
        return {"status": "Prediction queued", "trade_id": trade_id}
    except Exception as e:
        logger.error(f"Error processing trade webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def predict_for_trade(trade_id: int, db: AsyncSession):
    """Make predictions for different timeframes"""
    try:
        # Make predictions for different timeframes
        timeframes = ["short", "medium", "long"]
        results = []
        
        for timeframe in timeframes:
            request = PredictionRequest(
                trade_id=trade_id,
                timeframe=timeframe
            )
            
            result = await make_prediction(db, request)
            if result:
                results.append(result)
                
                # Store prediction in database
                # (implementation depends on your database schema)
                
                # Send notification if prediction exceeds threshold
                if abs(result.prediction_value) > 0.1:  # 10% change
                    send_prediction_alert(result)
        
        logger.info(f"Made {len(results)} predictions for trade {trade_id}")
    except Exception as e:
        logger.error(f"Prediction failed for trade {trade_id}: {str(e)}")

def send_prediction_alert(prediction):
    """Send alert for significant predictions"""
    # Implementation depends on your notification system
    pass
```

### 2. Scheduled Batch Predictions for Portfolio

This example shows how to set up a scheduled task that makes predictions for all stocks in a portfolio.

```python
import asyncio
import aioschedule
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_async_session
from app.schemas.ml import PredictionRequest
from app.ml.prediction_service import batch_predict
import logging

logger = logging.getLogger(__name__)

async def predict_portfolio():
    """Make predictions for all stocks in the portfolio"""
    try:
        # Get database session
        async with get_async_session() as db:
            # Get portfolio stocks (implementation depends on your database schema)
            portfolio_stocks = await get_portfolio_stocks(db)
            
            # Create prediction requests
            requests = [
                PredictionRequest(ticker=stock.ticker, timeframe="medium")
                for stock in portfolio_stocks
            ]
            
            # Make batch predictions
            results = await batch_predict(db, requests)
            
            # Process results
            for stock, result in zip(portfolio_stocks, results):
                if result:
                    # Update portfolio with prediction
                    await update_portfolio_prediction(db, stock.id, result)
                    
                    # Check for significant predictions
                    if abs(result.prediction_value) > 0.15:  # 15% change
                        await send_portfolio_alert(stock, result)
            
            logger.info(f"Updated predictions for {len(results)} portfolio stocks")
    except Exception as e:
        logger.error(f"Portfolio prediction failed: {str(e)}")

async def start_scheduler():
    """Start the scheduler for periodic predictions"""
    # Run portfolio predictions daily at 6 AM
    aioschedule.every().day.at("06:00").do(predict_portfolio)
    
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(60)

# Start the scheduler
if __name__ == "__main__":
    asyncio.run(start_scheduler())
```

## Best Practices

1. **Error Handling**: Always implement proper error handling for API calls
2. **Rate Limiting**: Respect API rate limits to avoid being throttled
3. **Caching**: Cache prediction results when appropriate to reduce API calls
4. **Validation**: Validate input data before sending to the API
5. **Monitoring**: Monitor prediction accuracy and model performance over time
6. **Security**: Never expose your API key in client-side code
7. **Batch Processing**: Use batch endpoints for multiple predictions to reduce overhead

## Troubleshooting

### Common Errors

1. **401 Unauthorized**: Check your API key
2. **400 Bad Request**: Check your request parameters
3. **404 Not Found**: Verify model ID or trade/company exists
4. **429 Too Many Requests**: You've exceeded the rate limit, implement backoff
5. **500 Internal Server Error**: Contact support with request details
