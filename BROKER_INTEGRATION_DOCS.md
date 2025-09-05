# Broker Integration Documentation

## Overview

The Insider Trading Application includes comprehensive broker integration capabilities that allow users to connect to multiple trading platforms, retrieve account information, place trades, and execute automated trading strategies based on insider filing signals. This document provides detailed information on the broker integration architecture, available endpoints, and usage examples.

## Architecture

The broker integration system consists of several key components:

1. **Broker Integration Module** (`broker_integration.py`)
   - Implements adapters for multiple broker APIs (Alpaca, Interactive Brokers, TD Ameritrade)
   - Provides a unified interface through the `BrokerManager` class
   - Includes the `InsiderTradingSignalGenerator` for generating trading signals

2. **Broker API Endpoints** (`broker_api.py`)
   - FastAPI router exposing REST endpoints for broker operations
   - Secured with OAuth2 authentication
   - Provides endpoints for connecting brokers, managing accounts, and executing trades

3. **Trading Strategy Module** (`trading_strategy.py`)
   - Implements trading strategies based on insider filing signals
   - Provides risk management features including position sizing, stop-loss, and take-profit
   - Includes portfolio management functionality

4. **Error Handling and Monitoring** (`error_handling.py`, `monitoring.py`)
   - Comprehensive error handling and logging
   - System health monitoring and metrics collection
   - Circuit breaker pattern to prevent cascading failures

## Supported Brokers

The application currently supports the following brokers:

1. **Alpaca**
   - Paper trading and live trading support
   - REST API integration
   - Real-time market data

2. **Interactive Brokers**
   - Client Portal API integration
   - Account management and trading capabilities
   - Historical market data

3. **TD Ameritrade**
   - OAuth2 authentication
   - Account information and trading
   - Market data and option chains

## API Endpoints

### Authentication

All broker API endpoints require authentication using a JWT token. To obtain a token:

```
POST /token
Content-Type: application/x-www-form-urlencoded

username=your_email@example.com&password=your_password
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Use this token in the Authorization header for all subsequent requests:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Broker Connection

#### Connect to a broker

```
POST /api/broker/connect
Content-Type: application/json
Authorization: Bearer your_token

{
  "broker_type": "alpaca",
  "api_key": "your_api_key",
  "api_secret": "your_api_secret",
  "paper_trading": true
}
```

Response:
```json
{
  "status": "connected",
  "broker_id": "alpaca_12345",
  "message": "Successfully connected to Alpaca"
}
```

#### List connected brokers

```
GET /api/broker/list
Authorization: Bearer your_token
```

Response:
```json
[
  {
    "broker_id": "alpaca_12345",
    "broker_type": "alpaca",
    "connected": true,
    "paper_trading": true
  }
]
```

### Account Information

#### Get account information

```
GET /api/broker/account?broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
{
  "account": {
    "id": "account_id",
    "cash": "10000.00",
    "equity": "15000.00",
    "buying_power": "20000.00",
    "status": "ACTIVE"
  }
}
```

#### Get positions

```
GET /api/broker/positions?broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
[
  {
    "symbol": "AAPL",
    "qty": "10",
    "avg_entry_price": "150.00",
    "market_value": "1600.00",
    "unrealized_pl": "100.00",
    "unrealized_pl_percent": "6.67",
    "side": "long"
  }
]
```

#### Get orders

```
GET /api/broker/orders?broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
[
  {
    "id": "order_id",
    "symbol": "AAPL",
    "qty": "10",
    "side": "buy",
    "type": "market",
    "status": "filled",
    "filled_at": "2023-01-01T12:00:00Z",
    "filled_avg_price": "150.00"
  }
]
```

### Trading

#### Place an order

```
POST /api/broker/order
Content-Type: application/json
Authorization: Bearer your_token

{
  "symbol": "AAPL",
  "quantity": 10,
  "side": "buy",
  "order_type": "market",
  "time_in_force": "day",
  "broker_name": "alpaca"
}
```

Response:
```json
{
  "orderId": "order_id",
  "status": "new",
  "symbol": "AAPL",
  "quantity": 10,
  "side": "buy"
}
```

#### Cancel an order

```
DELETE /api/broker/order/{order_id}?broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
{
  "status": "canceled",
  "order_id": "order_id"
}
```

### Market Data

#### Get market data

```
GET /api/broker/market-data/{symbol}?timeframe=1D&limit=5&broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
[
  {
    "timestamp": "2023-01-01T12:00:00Z",
    "open": 150.00,
    "high": 155.00,
    "low": 148.00,
    "close": 153.00,
    "volume": 1000000
  }
]
```

### Insider Trading Signals

#### Generate trading signals

```
GET /api/broker/signals?risk_profile_id=1
Authorization: Bearer your_token
```

Response:
```json
[
  {
    "symbol": "AAPL",
    "signal_type": "BUY",
    "confidence": 0.85,
    "position_size": 0.05,
    "insider_name": "John Doe",
    "insider_title": "Director",
    "transaction_value": 1000000,
    "filing_date": "2023-01-01",
    "source_url": "https://sec.gov/example"
  }
]
```

#### Execute trading signals

```
POST /api/broker/execute-signals
Content-Type: application/json
Authorization: Bearer your_token

{
  "risk_profile_id": 1,
  "broker_name": "alpaca"
}
```

Response:
```json
{
  "status": "success",
  "message": "Executed 1 trades",
  "trades_executed": 1,
  "trades": [
    {
      "symbol": "AAPL",
      "side": "buy",
      "quantity": 10,
      "price": 153.00,
      "order_id": "order_id",
      "status": "filled",
      "trade_plan": {
        "symbol": "AAPL",
        "signal_type": "BUY",
        "confidence": 0.85,
        "quantity": 10,
        "entry_price": 153.00,
        "stop_loss": 145.35,
        "take_profit": 175.95,
        "risk_reward_ratio": 2.5
      }
    }
  ]
}
```

### Portfolio Management

#### Get portfolio summary

```
GET /api/broker/portfolio?broker_name=alpaca
Authorization: Bearer your_token
```

Response:
```json
{
  "total_equity": 15000.00,
  "cash": 5000.00,
  "buying_power": 20000.00,
  "total_market_value": 10000.00,
  "total_cost_basis": 9500.00,
  "total_unrealized_pl": 500.00,
  "unrealized_pl_percent": 5.26,
  "position_count": 3,
  "cash_allocation": 33.33,
  "equity_allocation": 66.67,
  "recent_trades": [
    {
      "symbol": "AAPL",
      "signal_type": "BUY",
      "quantity": 10,
      "entry_price": 150.00,
      "created_at": "2023-01-01T12:00:00Z"
    }
  ]
}
```

#### Manage stop losses

```
POST /api/broker/manage-stop-losses
Content-Type: application/json
Authorization: Bearer your_token

{
  "broker_name": "alpaca"
}
```

Response:
```json
{
  "status": "success",
  "actions_taken": [
    {
      "symbol": "AAPL",
      "action": "stop_loss",
      "quantity": 10,
      "price": 145.00,
      "stop_loss": 145.35
    }
  ],
  "count": 1
}
```

## Risk Management Features

The broker integration includes professional-grade risk management features:

1. **Position Sizing**
   - Based on account value, signal confidence, and volatility
   - Adjustable through risk profiles
   - Prevents overexposure to any single position

2. **Dynamic Stop-Loss and Take-Profit**
   - Calculated based on signal confidence and risk profile
   - Automatically adjusted for market volatility
   - Provides favorable risk-reward ratios

3. **Circuit Breaker**
   - Halts trading during excessive losses
   - Configurable threshold in risk profile
   - Prevents cascading losses in volatile markets

4. **Market Condition Adjustments**
   - Adapts position sizing based on market conditions (bullish/bearish/neutral)
   - Reduces exposure during bearish markets
   - Increases exposure during bullish markets

5. **Sector Exposure Limits**
   - Prevents overconcentration in any single sector
   - Configurable through risk profiles
   - Ensures proper diversification

## Usage Examples

### Complete Trading Workflow

1. **Connect to a broker**

```python
import requests

# Authenticate
auth_response = requests.post(
    "http://localhost:8000/token",
    data={"username": "user@example.com", "password": "password123"}
)
token = auth_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Connect to Alpaca
broker_response = requests.post(
    "http://localhost:8000/api/broker/connect",
    headers=headers,
    json={
        "broker_type": "alpaca",
        "api_key": "your_api_key",
        "api_secret": "your_api_secret",
        "paper_trading": True
    }
)
print(broker_response.json())
```

2. **Generate and execute trading signals**

```python
# Generate signals based on risk profile
signals_response = requests.get(
    "http://localhost:8000/api/broker/signals?risk_profile_id=1",
    headers=headers
)
signals = signals_response.json()
print(f"Generated {len(signals)} trading signals")

# Execute signals
execute_response = requests.post(
    "http://localhost:8000/api/broker/execute-signals",
    headers=headers,
    json={"risk_profile_id": 1, "broker_name": "alpaca"}
)
result = execute_response.json()
print(f"Executed {result['trades_executed']} trades")
```

3. **Monitor portfolio and manage positions**

```python
# Get portfolio summary
portfolio_response = requests.get(
    "http://localhost:8000/api/broker/portfolio?broker_name=alpaca",
    headers=headers
)
portfolio = portfolio_response.json()
print(f"Portfolio equity: ${portfolio['total_equity']}")
print(f"Unrealized P&L: ${portfolio['total_unrealized_pl']} ({portfolio['unrealized_pl_percent']}%)")

# Manage stop losses
stop_loss_response = requests.post(
    "http://localhost:8000/api/broker/manage-stop-losses",
    headers=headers,
    json={"broker_name": "alpaca"}
)
stop_loss_result = stop_loss_response.json()
print(f"Managed stop losses for {stop_loss_result['count']} positions")
```

## Error Handling

All API endpoints return appropriate HTTP status codes and error messages:

- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Invalid or expired authentication token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server-side error

Example error response:
```json
{
  "error": "ValidationError",
  "message": "Invalid broker type",
  "details": {
    "broker_type": "Value must be one of: alpaca, interactive_brokers, td_ameritrade"
  }
}
```

## Monitoring and Health Checks

The application provides monitoring endpoints for system health and performance:

- `/health`: Basic health check
- `/monitoring/health`: Detailed health check with component status
- `/monitoring/metrics`: Application metrics and performance data
- `/monitoring/system-info`: System information and resource usage

## Future Enhancements

Planned enhancements for the broker integration:

1. **Persistent Broker Connections**
   - Store broker connections in database
   - Associate connections with user accounts
   - Automatic reconnection on application restart

2. **Advanced Trading Strategies**
   - Machine learning-based signal enhancement
   - Multi-factor strategy combining insider trading with technical analysis
   - Adaptive position sizing based on historical performance

3. **Additional Broker Support**
   - E*TRADE API integration
   - Robinhood API integration
   - International broker support

4. **Enhanced Portfolio Analytics**
   - Performance attribution
   - Risk metrics (Sharpe ratio, Sortino ratio, etc.)
   - Correlation analysis and diversification metrics
