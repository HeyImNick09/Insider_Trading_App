# Tutorials: Alpaca Paper Trading Integration

This document contains step-by-step tutorials to help you get the most out of the Alpaca Paper Trading Integration system.

## Table of Contents

- [Tutorial 1: Getting Started](#tutorial-1-getting-started)
- [Tutorial 2: Manual Trading](#tutorial-2-manual-trading)
- [Tutorial 3: Automated Trading](#tutorial-3-automated-trading)
- [Tutorial 4: Risk Management](#tutorial-4-risk-management)
- [Tutorial 5: Performance Analysis](#tutorial-5-performance-analysis)
- [Tutorial 6: API Integration](#tutorial-6-api-integration)
- [Tutorial 7: Advanced Configuration](#tutorial-7-advanced-configuration)

## Tutorial 1: Getting Started

This tutorial will guide you through the initial setup and configuration of the Alpaca Paper Trading Integration.

### Step 1: Create an Alpaca Paper Trading Account

1. Go to [Alpaca's website](https://alpaca.markets/)
2. Click "Get Started" and sign up for a free account
3. Choose "Paper Trading" when prompted
4. Complete the registration process

### Step 2: Generate API Keys

1. Log in to your Alpaca account
2. Navigate to "Paper Account" in the dashboard
3. Click on "API Keys" in the left sidebar
4. Click "Generate New Key"
5. Save your API key and secret in a secure location

### Step 3: Set Up Environment Variables

1. Create a `.env` file in the project root directory
2. Add the following lines:

```
ALPACA_API_KEY=your_alpaca_api_key
ALPACA_API_SECRET=your_alpaca_api_secret
API_KEY=your_api_key_for_authentication
DATABASE_URL=sqlite:///alpaca_trading.db
DEBUG=False
HOST=0.0.0.0
PORT=8000
AUTO_TRADING_ENABLED=False
```

3. Replace `your_alpaca_api_key` and `your_alpaca_api_secret` with your actual Alpaca API credentials
4. Generate a secure API key for authentication (you can use the `security_auditor.generate_secure_api_key()` method)

### Step 4: Start the Application

1. Open a terminal and navigate to the project directory
2. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`
3. Start the application:
   ```bash
   python -m alpaca_integration.main
   ```
4. Open your browser and navigate to `http://localhost:8000`

### Step 5: Configure Basic Settings

1. Click on "Settings" in the navigation bar
2. Verify that your API credentials are correctly loaded
3. Configure basic trading parameters:
   - Max Position Size: 0.1 (10% of portfolio)
   - Max Positions: 10
   - Min Confidence: 0.7
4. Configure risk management parameters:
   - Stop Loss %: 5%
   - Take Profit %: 15%
   - Circuit Breaker Daily Loss: 3%
   - Circuit Breaker Max Drawdown: 15%
5. Click "Save Settings"

## Tutorial 2: Manual Trading

This tutorial will guide you through placing manual trades using the Alpaca Paper Trading Integration.

### Step 1: Access the Manual Trading Interface

1. Click on "Manual Trading" in the navigation bar
2. Verify that your account information is displayed correctly

### Step 2: Get a Quote

1. Enter a stock symbol (e.g., "AAPL") in the Symbol field
2. Click "Get Quote"
3. Review the quote information:
   - Bid Price: The highest price a buyer is willing to pay
   - Ask Price: The lowest price a seller is willing to accept
   - Last Price: The price of the most recent trade
   - Updated: The time of the last quote update

### Step 3: Place a Market Order

1. Select "Market" from the Order Type dropdown
2. Select "Buy" as the Side
3. Enter the quantity of shares (e.g., 10)
4. Select "Day" as the Time in Force
5. Review the order preview
6. Click "Place Order"
7. Confirm the order in the confirmation modal

### Step 4: Place a Limit Order

1. Select "Limit" from the Order Type dropdown
2. Select "Buy" as the Side
3. Enter the quantity of shares (e.g., 10)
4. Enter the limit price (e.g., $150.00)
5. Select "Day" as the Time in Force
6. Review the order preview
7. Click "Place Order"
8. Confirm the order in the confirmation modal

### Step 5: Use Risk Management

1. Check the "Use Risk Management" checkbox
2. Enter the Stop Loss % (e.g., 5%)
3. Enter the Take Profit % (e.g., 15%)
4. Place your order as usual
5. The system will automatically create stop loss and take profit orders

### Step 6: Monitor Your Orders

1. Check the "Open Orders" table to see your pending orders
2. Check the "Order History" table to see your executed orders
3. Use the "Refresh" buttons to update the tables

### Step 7: Close a Position

1. Go to the Dashboard
2. Find the position you want to close in the "Open Positions" table
3. Click the "Close" button in the Actions column
4. Confirm the action when prompted

## Tutorial 3: Automated Trading

This tutorial will guide you through setting up and using the automated trading system.

### Step 1: Configure Signal Evaluation Parameters

1. Click on "Settings" in the navigation bar
2. Configure signal evaluation parameters:
   - Min Signal Age: 5 minutes
   - Max Signal Age: 24 hours
   - Max Sector Exposure: 25%
3. Select your preferred signal types:
   - Insider Buy
   - Earnings Beat
   - Analyst Upgrade
4. Click "Save Settings"

### Step 2: Start Automated Trading

1. Go to the Dashboard
2. Check that the market is open (indicated by the "Market Open" status in the top-right corner)
3. Click the "Start" button in the Auto Trading Status card
4. Verify that the status changes to "Running"

### Step 3: Monitor Automated Trading

1. Check the "Auto Trading Status" card for:
   - Status: Should be "Running"
   - Circuit Breaker: Should be "Not Triggered"
   - Last Check: Should update regularly
   - Processed Signals: Should increase as signals are processed
2. Monitor the "Open Positions" table for new positions
3. Monitor the "Recent Orders" table for new orders

### Step 4: Stop Automated Trading

1. Click the "Stop" button in the Auto Trading Status card
2. Verify that the status changes to "Stopped"

### Step 5: Handle Circuit Breaker Events

If the circuit breaker is triggered:

1. Check the logs for the reason (daily loss or max drawdown)
2. Analyze the market conditions and your portfolio
3. Make any necessary adjustments to your settings
4. Click the "Reset Circuit Breaker" button when ready to resume trading

## Tutorial 4: Risk Management

This tutorial will guide you through the risk management features of the Alpaca Paper Trading Integration.

### Step 1: Understand Position Sizing

The system calculates position size based on:

1. Portfolio value
2. Signal confidence
3. Market volatility
4. Maximum position size setting

Example calculation:
- Portfolio value: $100,000
- Max position size: 10%
- Signal confidence: 0.8
- Confidence factor: 0.5 + (0.8 * 0.5) = 0.9
- Volatility factor: 1.0 (no volatility adjustment)
- Position size: $100,000 * 0.1 * 0.9 * 1.0 = $9,000

### Step 2: Configure Stop Loss and Take Profit

1. Click on "Settings" in the navigation bar
2. Set the default stop loss percentage (e.g., 5%)
3. Set the default take profit percentage (e.g., 15%)
4. Click "Save Settings"

The system will adjust these values based on signal confidence:
- For a high-confidence signal (0.9):
  - Adjusted stop loss: 5% * (1.5 - 0.9) = 3%
  - Adjusted take profit: 15% * 0.9 = 13.5%
- For a medium-confidence signal (0.7):
  - Adjusted stop loss: 5% * (1.5 - 0.7) = 4%
  - Adjusted take profit: 15% * 0.7 = 10.5%

### Step 3: Configure Circuit Breaker

1. Click on "Settings" in the navigation bar
2. Set the circuit breaker daily loss percentage (e.g., 3%)
3. Set the circuit breaker max drawdown percentage (e.g., 15%)
4. Click "Save Settings"

The circuit breaker will trigger if:
- The portfolio loses more than 3% in a single day
- The portfolio drawdown exceeds 15% from its peak

### Step 4: Configure Sector Exposure Limits

1. Click on "Settings" in the navigation bar
2. Set the maximum sector exposure percentage (e.g., 25%)
3. Click "Save Settings"

The system will limit exposure to any single sector to 25% of the portfolio.

### Step 5: Monitor Risk Metrics

1. Go to the Dashboard
2. Check the "Performance Metrics" card for:
   - Max Drawdown: Maximum peak-to-trough decline
   - Sharpe Ratio: Risk-adjusted return
   - Sortino Ratio: Downside risk-adjusted return
3. Monitor these metrics regularly to assess the risk of your trading strategy

## Tutorial 5: Performance Analysis

This tutorial will guide you through analyzing the performance of your trading strategy.

### Step 1: Analyze Portfolio Performance

1. Go to the Dashboard
2. Check the "Portfolio Performance" chart
3. Use the timeframe dropdown to view different periods (1D, 1W, 1M, 3M, 1Y, ALL)
4. Analyze the performance metrics:
   - Total Return: Overall return since inception
   - Annualized Return: Return annualized
   - Sharpe Ratio: Risk-adjusted return
   - Max Drawdown: Maximum peak-to-trough decline
   - Win Rate: Percentage of winning trades
   - Profit Factor: Gross profit divided by gross loss

### Step 2: Analyze Signal Performance

1. Go to the Performance page (or API endpoint `/api/v1/paper-trading/performance/signals`)
2. Check the performance of different signal types:
   - Count: Number of signals
   - Win Rate: Percentage of winning signals
   - Avg Return: Average return per signal
   - Max Return: Maximum return
   - Min Return: Minimum return
   - Sharpe Ratio: Risk-adjusted return
   - Profit Factor: Gross profit divided by gross loss
3. Identify the best-performing signal types
4. Update your preferred signal types in Settings based on this analysis

### Step 3: Analyze Sector Performance

1. Go to the Performance page (or API endpoint `/api/v1/paper-trading/performance/sectors`)
2. Check the performance of different sectors:
   - Count: Number of trades
   - Win Rate: Percentage of winning trades
   - Avg Return: Average return per trade
   - Total Profit/Loss: Total profit or loss
   - Weight: Portfolio weight
3. Identify the best-performing sectors
4. Consider adjusting your sector exposure limits based on this analysis

### Step 4: Analyze Daily Performance

1. Go to the Performance page (or API endpoint `/api/v1/paper-trading/performance/daily`)
2. Check the daily performance metrics:
   - Date: Trading day
   - Equity: Portfolio value at the end of the day
   - Daily Return: Return for the day
   - Cumulative Return: Cumulative return since inception
3. Identify patterns in daily performance
4. Look for days with significant gains or losses and analyze the causes

### Step 5: Analyze Trade History

1. Go to the Performance page (or API endpoint `/api/v1/paper-trading/trades`)
2. Check the trade history:
   - Symbol: Stock symbol
   - Side: Buy or sell
   - Qty: Number of shares
   - Entry Price: Price at entry
   - Exit Price: Price at exit
   - Entry Time: Time of entry
   - Exit Time: Time of exit
   - Profit/Loss: Profit or loss
   - Profit/Loss %: Profit or loss percentage
   - Signal Type: Type of signal
   - Confidence: Signal confidence
   - Holding Period: Duration of the trade
3. Analyze your best and worst trades
4. Look for patterns in successful and unsuccessful trades

## Tutorial 6: API Integration

This tutorial will guide you through integrating with the Alpaca Paper Trading Integration API.

### Step 1: Authentication

All API endpoints require authentication using the `X-API-Key` header:

```
X-API-Key: your_api_key
```

Example using curl:

```bash
curl -H "X-API-Key: your_api_key" http://localhost:8000/api/v1/paper-trading/status
```

Example using Python requests:

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key}

response = requests.get("http://localhost:8000/api/v1/paper-trading/status", headers=headers)
data = response.json()
print(data)
```

### Step 2: Get Account Information

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key}

response = requests.get("http://localhost:8000/api/v1/paper-trading/account", headers=headers)
account = response.json()

print(f"Portfolio Value: ${account['portfolio_value']}")
print(f"Cash: ${account['cash']}")
print(f"Buying Power: ${account['buying_power']}")
```

### Step 3: Get Positions

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key}

response = requests.get("http://localhost:8000/api/v1/paper-trading/positions", headers=headers)
positions = response.json()

for position in positions:
    print(f"{position['symbol']}: {position['qty']} shares, P/L: ${position['unrealized_pl']}")
```

### Step 4: Place an Order

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key, "Content-Type": "application/json"}

order_data = {
    "symbol": "AAPL",
    "qty": 10,
    "side": "buy",
    "order_type": "market",
    "time_in_force": "day"
}

response = requests.post(
    "http://localhost:8000/api/v1/paper-trading/orders",
    headers=headers,
    json=order_data
)

order = response.json()
print(f"Order placed: {order['id']}")
```

### Step 5: Get Performance

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key}

response = requests.get(
    "http://localhost:8000/api/v1/paper-trading/performance",
    headers=headers,
    params={"period": "1M", "timeframe": "1D"}
)

performance = response.json()
print(f"Total Return: {performance['total_return']}%")
print(f"Sharpe Ratio: {performance['sharpe_ratio']}")
```

### Step 6: Control Auto Trading

```python
import requests

api_key = "your_api_key"
headers = {"X-API-Key": api_key}

# Start auto trading
response = requests.post(
    "http://localhost:8000/api/v1/paper-trading/auto-trading/start",
    headers=headers
)
print(response.json())

# Get auto trading status
response = requests.get(
    "http://localhost:8000/api/v1/paper-trading/auto-trading/status",
    headers=headers
)
status = response.json()
print(f"Auto Trading: {status['status']}")
print(f"Circuit Breaker: {status['circuit_breaker_triggered']}")

# Stop auto trading
response = requests.post(
    "http://localhost:8000/api/v1/paper-trading/auto-trading/stop",
    headers=headers
)
print(response.json())
```

### Step 7: Process a Signal

```python
import requests
from datetime import datetime

api_key = "your_api_key"
headers = {"X-API-Key": api_key, "Content-Type": "application/json"}

signal_data = {
    "id": "test_signal_id",
    "symbol": "NVDA",
    "company_name": "NVIDIA Corporation",
    "signal_type": "Insider Buy",
    "direction": "buy",
    "confidence": 0.85,
    "generated_at": datetime.now().isoformat(),
    "source": "SEC Form 4",
    "description": "CFO purchased 5,000 shares"
}

response = requests.post(
    "http://localhost:8000/api/v1/paper-trading/signals",
    headers=headers,
    json=signal_data
)

result = response.json()
print(f"Signal processed: {result['status']}")
print(f"Message: {result['message']}")
```

## Tutorial 7: Advanced Configuration

This tutorial will guide you through advanced configuration options for the Alpaca Paper Trading Integration.

### Step 1: Configure Database

By default, the system uses SQLite for the database. To use PostgreSQL:

1. Install PostgreSQL and create a database
2. Update the `DATABASE_URL` in your `.env` file:

```
DATABASE_URL=postgresql://username:password@localhost:5432/alpaca_trading
```

3. Restart the application

### Step 2: Configure Logging

The system uses Python's logging module. To customize logging:

1. Create a `logging.conf` file in the project root
2. Configure the loggers, handlers, and formatters
3. Update the `main.py` file to use your logging configuration

Example `logging.conf`:

```ini
[loggers]
keys=root,trading,performance,errors,api

[handlers]
keys=consoleHandler,fileHandler,tradingFileHandler,performanceFileHandler,errorsFileHandler,apiFileHandler

[formatters]
keys=simpleFormatter,detailedFormatter

[logger_root]
level=INFO
handlers=consoleHandler,fileHandler

[logger_trading]
level=INFO
handlers=tradingFileHandler
qualname=trading
propagate=0

[logger_performance]
level=INFO
handlers=performanceFileHandler
qualname=performance
propagate=0

[logger_errors]
level=ERROR
handlers=errorsFileHandler
qualname=errors
propagate=0

[logger_api]
level=INFO
handlers=apiFileHandler
qualname=api
propagate=0

[handler_consoleHandler]
class=StreamHandler
level=INFO
formatter=simpleFormatter
args=(sys.stdout,)

[handler_fileHandler]
class=FileHandler
level=INFO
formatter=detailedFormatter
args=('logs/app.log',)

[handler_tradingFileHandler]
class=FileHandler
level=INFO
formatter=detailedFormatter
args=('logs/trades.log',)

[handler_performanceFileHandler]
class=FileHandler
level=INFO
formatter=detailedFormatter
args=('logs/performance.log',)

[handler_errorsFileHandler]
class=FileHandler
level=ERROR
formatter=detailedFormatter
args=('logs/errors.log',)

[handler_apiFileHandler]
class=FileHandler
level=INFO
formatter=detailedFormatter
args=('logs/api.log',)

[formatter_simpleFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(message)s

[formatter_detailedFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(message)s
datefmt=%Y-%m-%d %H:%M:%S
```

### Step 3: Configure Performance Optimization

To optimize performance for high-frequency trading:

1. Update the `config/settings.py` file:

```python
# Performance optimization settings
QUOTE_CACHE_TTL = 1.0  # Quote cache time-to-live in seconds
BAR_CACHE_TTL = 60.0   # Bar cache time-to-live in seconds
MAX_WORKERS = 10       # Maximum number of worker threads
BATCH_SIZE = 100       # Batch size for processing
```

2. Restart the application

### Step 4: Configure Error Handling

To customize error handling:

1. Update the `config/settings.py` file:

```python
# Error handling settings
MAX_RETRIES = 3             # Maximum number of retry attempts
BASE_DELAY = 1.0            # Initial delay between retries in seconds
MAX_DELAY = 60.0            # Maximum delay between retries in seconds
BACKOFF_FACTOR = 2.0        # Factor to multiply delay by after each retry
FAILURE_THRESHOLD = 5       # Number of failures before opening circuit
RECOVERY_TIMEOUT = 60.0     # Time in seconds to wait before trying again
```

2. Restart the application

### Step 5: Configure Security

To enhance security:

1. Generate a secure API key:

```python
from alpaca_integration.utils.security_audit import security_auditor

api_key = security_auditor.generate_secure_api_key()
print(f"Secure API key: {api_key}")
```

2. Update the `API_KEY` in your `.env` file
3. Run a security audit:

```python
from alpaca_integration.utils.security_audit import security_auditor

results = security_auditor.run_security_audit()
report = security_auditor.generate_security_report()
print(report)
```

4. Address any security issues identified in the report

### Step 6: Configure CORS

To configure Cross-Origin Resource Sharing (CORS):

1. Update the `main.py` file:

```python
# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

2. Restart the application

### Step 7: Configure WebSockets

To configure WebSockets for real-time updates:

1. Update the `main.py` file:

```python
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Send updates every second
            await asyncio.sleep(1)
            
            # Get data
            account = alpaca.get_account()
            positions = alpaca.get_positions()
            
            # Send data
            await websocket.send_json({
                "type": "update",
                "data": {
                    "account": account,
                    "positions": positions
                }
            })
    except WebSocketDisconnect:
        pass
```

2. Update the frontend JavaScript to connect to the WebSocket:

```javascript
const ws = new WebSocket(`ws://${window.location.host}/ws`);

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    if (data.type === "update") {
        updateAccountInfo(data.data.account);
        updatePositionsTable(data.data.positions);
    }
};
```

3. Restart the application
