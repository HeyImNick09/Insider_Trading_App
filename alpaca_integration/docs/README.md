# Alpaca Paper Trading Integration

## Overview

The Alpaca Paper Trading Integration is a professional-grade system that connects insider trading signals with Alpaca's paper trading platform. It provides a complete solution for evaluating trading signals, executing trades automatically, managing risk, tracking performance, and visualizing results through a modern web interface.

This integration is designed to be:

- **Professional-grade**: Implements advanced risk management features used by professional traders
- **Modular**: Well-structured codebase with clear separation of concerns
- **Scalable**: Designed to handle high-frequency trading and large volumes of signals
- **Secure**: Implements authentication, error handling, and security best practices
- **User-friendly**: Provides intuitive web interface for monitoring and control

## Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Core Components](#core-components)
- [API Reference](#api-reference)
- [Frontend](#frontend)
- [Testing](#testing)
- [Performance Optimization](#performance-optimization)
- [Error Handling](#error-handling)
- [Security](#security)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## Architecture

The system follows a modular architecture with the following main components:

- **AlpacaConnector**: Handles all communication with Alpaca's API
- **SignalEvaluator**: Filters and ranks insider trading signals
- **TradeExecutor**: Executes trades based on signals with risk management
- **PerformanceTracker**: Analyzes trading results and calculates metrics
- **API Layer**: Provides RESTful endpoints for interacting with the system
- **Frontend**: Web interface for monitoring and controlling the system

### Directory Structure

```
alpaca_integration/
├── api/                  # API endpoints
│   ├── __init__.py
│   ├── models.py         # Request/response models
│   └── routes.py         # API routes
├── config/               # Configuration
│   ├── __init__.py
│   └── settings.py       # Settings and parameters
├── connectors/           # External API connectors
│   ├── __init__.py
│   ├── alpaca_connector.py  # Alpaca API connector
│   └── stream_connector.py  # Streaming data connector
├── models/               # Data models
│   ├── __init__.py
│   ├── database.py       # Database models
│   └── signal.py         # Signal models
├── utils/                # Utility classes
│   ├── __init__.py
│   ├── error_handling.py # Error handling utilities
│   ├── monitoring.py     # Logging and monitoring
│   ├── performance_optimizations.py  # Performance optimizations
│   ├── security_audit.py # Security audit utilities
│   ├── signal_evaluator.py  # Signal evaluation
│   ├── trade_executor.py    # Trade execution
│   └── performance_tracker.py  # Performance tracking
├── static/               # Static assets
│   ├── css/              # CSS stylesheets
│   ├── js/               # JavaScript files
│   └── img/              # Images
├── templates/            # HTML templates
│   ├── dashboard.html    # Dashboard template
│   ├── index.html        # Landing page
│   ├── manual_trading.html  # Manual trading interface
│   └── settings.html     # Settings panel
├── tests/                # Tests
│   ├── __init__.py
│   ├── test_alpaca_connector.py  # AlpacaConnector tests
│   ├── test_signal_evaluator.py  # SignalEvaluator tests
│   ├── test_trade_executor.py    # TradeExecutor tests
│   └── test_api_routes.py        # API tests
├── docs/                 # Documentation
├── main.py               # Main application entry point
└── requirements.txt      # Dependencies
```

## Installation

### Prerequisites

- Python 3.8+
- Alpaca paper trading account with API keys
- PostgreSQL (optional, SQLite is used by default)

### Setup

1. Clone the repository:

```bash
git clone https://github.com/yourusername/insider-trading-app.git
cd insider-trading-app
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Set up environment variables:

Create a `.env` file in the project root with the following variables:

```
ALPACA_API_KEY=your_alpaca_api_key
ALPACA_API_SECRET=your_alpaca_api_secret
API_KEY=your_api_key_for_authentication
DATABASE_URL=sqlite:///alpaca_trading.db  # Or PostgreSQL URL
DEBUG=False
HOST=0.0.0.0
PORT=8000
AUTO_TRADING_ENABLED=False
```

## Configuration

The system is configured through environment variables and the `config/settings.py` file. The main configuration parameters include:

### API Configuration

- `ALPACA_API_KEY`: Your Alpaca API key
- `ALPACA_API_SECRET`: Your Alpaca API secret
- `PAPER_TRADING`: Whether to use paper trading (default: True)

### Trading Parameters

- `MAX_POSITION_SIZE`: Maximum position size as percentage of portfolio (default: 0.1)
- `MAX_POSITIONS`: Maximum number of open positions (default: 10)
- `MIN_CONFIDENCE_THRESHOLD`: Minimum confidence threshold for signals (default: 0.7)

### Risk Management Parameters

- `STOP_LOSS_PERCENT`: Default stop loss percentage (default: 0.05)
- `TAKE_PROFIT_PERCENT`: Default take profit percentage (default: 0.15)
- `CIRCUIT_BREAKER_DAILY_LOSS`: Daily loss percentage that triggers circuit breaker (default: 0.03)
- `CIRCUIT_BREAKER_MAX_DRAWDOWN`: Maximum drawdown percentage that triggers circuit breaker (default: 0.15)

### Signal Evaluation Parameters

- `MIN_SIGNAL_AGE_MINUTES`: Minimum age of signal before trading (default: 5)
- `MAX_SIGNAL_AGE_HOURS`: Maximum age of signal to consider (default: 24)
- `PREFERRED_SIGNAL_TYPES`: List of preferred signal types (default: ["Insider Buy", "Earnings Beat", "Analyst Upgrade"])
- `SECTOR_EXPOSURE_LIMIT`: Maximum exposure per sector (default: 0.25)
- `MAX_SIGNALS_PER_SECTOR`: Maximum number of signals per sector (default: 3)

## Core Components

### AlpacaConnector

The `AlpacaConnector` class handles all communication with Alpaca's API. It provides methods for:

- Account information
- Order placement with risk management
- Position management
- Market data retrieval
- Portfolio history

Example usage:

```python
from alpaca_integration.connectors.alpaca_connector import AlpacaConnector

# Initialize connector
connector = AlpacaConnector(paper_trading=True)

# Get account information
account = connector.get_account()
print(f"Portfolio value: ${account['portfolio_value']}")

# Place order with risk management
order = connector.place_order_with_risk_management(
    symbol="AAPL",
    side="buy",
    qty=10,
    confidence=0.8
)
```

### SignalEvaluator

The `SignalEvaluator` class filters and ranks insider trading signals based on various criteria:

- Confidence score
- Signal age
- Signal type
- Market cap
- Sector diversification

Example usage:

```python
from alpaca_integration.utils.signal_evaluator import SignalEvaluator

# Initialize evaluator
evaluator = SignalEvaluator()

# Filter signals
filtered_signals = evaluator.filter_signals(signals)

# Rank signals
ranked_signals = evaluator.rank_signals(filtered_signals)

# Get best signals
best_signals = evaluator.get_best_signals(
    signals=signals,
    limit=5,
    current_positions=["AAPL", "MSFT"]
)

# Calculate position size
position_size, metadata = evaluator.calculate_position_size(
    signal=signal,
    portfolio_value=100000.0
)

# Calculate risk parameters
risk_params = evaluator.calculate_risk_parameters(
    signal=signal,
    current_price=150.0,
    position_size=10000.0
)
```

### TradeExecutor

The `TradeExecutor` class executes trades based on signals with risk management:

- Automated trading loop
- Market hours checking
- Circuit breaker implementation
- Position management
- Signal processing

Example usage:

```python
from alpaca_integration.connectors.alpaca_connector import AlpacaConnector
from alpaca_integration.utils.signal_evaluator import SignalEvaluator
from alpaca_integration.utils.trade_executor import TradeExecutor

# Initialize dependencies
connector = AlpacaConnector(paper_trading=True)
evaluator = SignalEvaluator()

# Initialize executor
executor = TradeExecutor(
    alpaca_connector=connector,
    signal_evaluator=evaluator
)

# Start automated trading
executor.start()

# Get status
status = executor.get_status()
print(f"Running: {status['running']}")
print(f"Circuit breaker: {status['circuit_breaker_triggered']}")

# Stop automated trading
executor.stop()

# Reset circuit breaker
executor.reset_circuit_breaker()
```

### PerformanceTracker

The `PerformanceTracker` class analyzes trading results and calculates performance metrics:

- Portfolio performance
- Position performance
- Signal performance
- Daily performance
- Trade history

Example usage:

```python
from alpaca_integration.connectors.alpaca_connector import AlpacaConnector
from alpaca_integration.utils.performance_tracker import PerformanceTracker

# Initialize dependencies
connector = AlpacaConnector(paper_trading=True)

# Initialize tracker
tracker = PerformanceTracker(alpaca_connector=connector)

# Get portfolio performance
performance = tracker.get_portfolio_performance(period="1M", timeframe="1D")
print(f"Total return: {performance['total_return']}%")
print(f"Sharpe ratio: {performance['sharpe_ratio']}")

# Get position performance
positions = tracker.get_position_performance()

# Get signal performance
signal_performance = tracker.get_signal_performance()

# Get daily performance
daily_performance = tracker.get_daily_performance(days=30)

# Get trade history
trade_history = tracker.get_trade_history(limit=100)

# Get performance summary
summary = tracker.get_performance_summary()
```

## API Reference

The system provides a RESTful API for interacting with the Alpaca paper trading integration. All endpoints require API key authentication via the `X-API-Key` header.

### Authentication

All API endpoints require authentication using the `X-API-Key` header:

```
X-API-Key: your_api_key
```

### Endpoints

#### Status

- `GET /api/v1/paper-trading/status`: Get paper trading status

#### Account

- `GET /api/v1/paper-trading/account`: Get account information

#### Positions

- `GET /api/v1/paper-trading/positions`: Get current positions

#### Orders

- `GET /api/v1/paper-trading/orders`: Get orders
- `POST /api/v1/paper-trading/orders`: Place an order
- `DELETE /api/v1/paper-trading/orders/{order_id}`: Cancel an order

#### Performance

- `GET /api/v1/paper-trading/performance`: Get portfolio performance
- `GET /api/v1/paper-trading/performance/positions`: Get position performance
- `GET /api/v1/paper-trading/performance/signals`: Get signal performance
- `GET /api/v1/paper-trading/performance/sectors`: Get sector performance

#### Auto Trading

- `GET /api/v1/paper-trading/auto-trading/status`: Get auto trading status
- `POST /api/v1/paper-trading/auto-trading/start`: Start auto trading
- `POST /api/v1/paper-trading/auto-trading/stop`: Stop auto trading
- `POST /api/v1/paper-trading/auto-trading/reset-circuit-breaker`: Reset circuit breaker

#### Signals

- `POST /api/v1/paper-trading/signals`: Process a trading signal

## Frontend

The system includes a web interface for monitoring and controlling the paper trading integration:

### Dashboard

The dashboard provides an overview of the trading system:

- Portfolio summary
- Performance chart
- Open positions
- Recent orders
- Auto trading status

### Manual Trading

The manual trading interface allows users to:

- Place orders manually
- View account information
- View open positions
- View order history

### Settings

The settings panel allows users to configure:

- API keys
- Trading parameters
- Risk management parameters
- Signal evaluation parameters
- Auto trading settings

## Testing

The system includes comprehensive tests for all core components:

### Unit Tests

- `test_alpaca_connector.py`: Tests for AlpacaConnector
- `test_signal_evaluator.py`: Tests for SignalEvaluator
- `test_trade_executor.py`: Tests for TradeExecutor

### Integration Tests

- `test_api_routes.py`: Tests for API endpoints

### Running Tests

```bash
pytest
```

## Performance Optimization

The system includes performance optimizations for high-frequency trading:

### Caching

- Quote caching
- Bar caching
- Technical indicator caching

### Parallel Processing

- Parallel quote fetching
- Parallel bar fetching
- Parallel order placement

### Rate Limiting

- API rate limit tracking
- Backoff strategies

### Batch Processing

- Batch signal processing
- Batch order placement

## Error Handling

The system includes comprehensive error handling and recovery mechanisms:

### Retry Logic

- Automatic retry for transient errors
- Exponential backoff

### Circuit Breakers

- Service circuit breakers
- Trading circuit breakers

### Fallback Strategies

- Fallback for API errors
- Fallback for market data

### Monitoring

- Error logging
- Performance monitoring
- Circuit breaker events

## Security

The system includes security features and best practices:

### Authentication

- API key authentication
- JWT token support

### Input Validation

- Pydantic models for request validation
- Parameter validation

### Secure Configuration

- Environment variables for sensitive data
- Secure API key storage

### Security Audit

- Security audit utilities
- Vulnerability scanning

## Deployment

### Prerequisites

- Docker
- Docker Compose
- Alpaca paper trading account with API keys

### Deployment Steps

1. Build the Docker image:

```bash
docker build -t alpaca-integration .
```

2. Create a `.env` file with your configuration:

```
ALPACA_API_KEY=your_alpaca_api_key
ALPACA_API_SECRET=your_alpaca_api_secret
API_KEY=your_api_key_for_authentication
DATABASE_URL=postgresql://user:password@db:5432/alpaca_trading
DEBUG=False
HOST=0.0.0.0
PORT=8000
AUTO_TRADING_ENABLED=False
```

3. Start the services:

```bash
docker-compose up -d
```

4. Access the dashboard at `http://localhost:8000`

### Continuous Integration/Deployment

The system includes GitHub Actions workflows for CI/CD:

- `.github/workflows/test.yml`: Run tests on push
- `.github/workflows/deploy.yml`: Deploy to production on release

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -am 'Add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.
