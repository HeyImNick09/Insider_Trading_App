# User Guide: Alpaca Paper Trading Integration

## Introduction

Welcome to the Alpaca Paper Trading Integration user guide. This document will help you get started with the system and guide you through its main features and functionalities.

The Alpaca Paper Trading Integration is a professional-grade system that connects insider trading signals with Alpaca's paper trading platform. It allows you to:

- Evaluate and filter insider trading signals
- Execute trades automatically based on signals
- Manage risk with professional-grade features
- Track performance with comprehensive metrics
- Monitor your portfolio through a modern web interface

This guide is designed for both beginners and experienced traders who want to leverage insider trading signals for paper trading.

## Table of Contents

- [Getting Started](#getting-started)
- [Dashboard Overview](#dashboard-overview)
- [Manual Trading](#manual-trading)
- [Automated Trading](#automated-trading)
- [Settings Configuration](#settings-configuration)
- [Performance Analysis](#performance-analysis)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)

## Getting Started

### Prerequisites

Before you begin, make sure you have:

1. An Alpaca paper trading account
2. Alpaca API key and secret
3. Basic understanding of trading concepts

### Installation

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
DATABASE_URL=sqlite:///alpaca_trading.db
DEBUG=False
HOST=0.0.0.0
PORT=8000
AUTO_TRADING_ENABLED=False
```

5. Start the application:

```bash
python -m alpaca_integration.main
```

6. Access the dashboard at `http://localhost:8000`

### First-Time Setup

When you first access the dashboard, you'll need to:

1. Enter your Alpaca API credentials in the Settings page
2. Configure your trading parameters
3. Set up risk management settings
4. Configure signal evaluation parameters

## Dashboard Overview

The dashboard is your central hub for monitoring and controlling your trading activities. It provides a comprehensive overview of your portfolio, performance, positions, and orders.

### Portfolio Summary

At the top of the dashboard, you'll find the portfolio summary cards:

- **Portfolio Value**: Total value of your portfolio
- **Cash Balance**: Available cash for trading
- **Daily P/L**: Profit/loss for the current day
- **Open Positions**: Number of open positions

### Performance Chart

The performance chart shows your portfolio value over time. You can adjust the timeframe using the dropdown menu in the top-right corner of the chart card.

Available timeframes:
- 1D (1 day)
- 1W (1 week)
- 1M (1 month)
- 3M (3 months)
- 1Y (1 year)
- ALL (All time)

### Performance Metrics

Next to the performance chart, you'll find key performance metrics:

- **Total Return**: Overall return since inception
- **Annualized Return**: Return annualized
- **Sharpe Ratio**: Risk-adjusted return
- **Max Drawdown**: Maximum peak-to-trough decline
- **Win Rate**: Percentage of winning trades
- **Profit Factor**: Gross profit divided by gross loss

### Open Positions

The open positions table shows all your current positions with the following information:

- **Symbol**: Stock symbol
- **Quantity**: Number of shares
- **Entry Price**: Average entry price
- **Current Price**: Current market price
- **Market Value**: Current value of the position
- **Unrealized P/L**: Unrealized profit/loss
- **Unrealized P/L %**: Unrealized profit/loss percentage

You can close a position by clicking the "Close" button in the Actions column.

### Recent Orders

The recent orders table shows your most recent orders with the following information:

- **Symbol**: Stock symbol
- **Side**: Buy or sell
- **Qty**: Number of shares
- **Type**: Order type (market, limit, etc.)
- **Status**: Order status (new, filled, canceled, etc.)
- **Created**: Order creation time

### Auto Trading Status

The auto trading status card shows the current status of the automated trading system:

- **Status**: Running or stopped
- **Circuit Breaker**: Whether the circuit breaker is triggered
- **Last Check**: Time of the last check
- **Processed Signals**: Number of processed signals
- **Max Positions**: Maximum number of positions
- **Max Position Size**: Maximum position size as percentage of portfolio

You can control the automated trading system using the buttons:
- **Start**: Start automated trading
- **Stop**: Stop automated trading
- **Reset Circuit Breaker**: Reset the circuit breaker if triggered

## Manual Trading

The manual trading interface allows you to place orders manually and monitor your account, positions, and orders.

### Placing an Order

To place an order:

1. Enter the stock symbol in the Symbol field
2. Click "Get Quote" to see the current price
3. Select the order type (Market, Limit, Stop, Stop Limit)
4. Select the side (Buy or Sell)
5. Enter the quantity of shares
6. Select the time in force (Day, GTC, IOC, FOK)
7. For limit orders, enter the limit price
8. For stop orders, enter the stop price
9. Optionally, enable risk management to automatically set stop loss and take profit orders
10. Review the order preview
11. Click "Place Order"
12. Confirm the order in the confirmation modal

### Account Information

The account information card shows:

- **Portfolio Value**: Total value of your portfolio
- **Cash**: Available cash for trading
- **Buying Power**: Available buying power
- **Equity**: Total equity

### Open Orders

The open orders table shows all your open orders with the following information:

- **Symbol**: Stock symbol
- **Side**: Buy or sell
- **Qty**: Number of shares
- **Type**: Order type
- **Status**: Order status
- **Actions**: Cancel button

### Order History

The order history table shows your past orders with the following information:

- **Symbol**: Stock symbol
- **Side**: Buy or sell
- **Qty**: Number of shares
- **Price**: Execution price
- **Status**: Order status
- **Time**: Execution time

## Automated Trading

The automated trading system executes trades based on insider trading signals according to your configured parameters.

### How It Works

1. The system periodically checks for new insider trading signals
2. Signals are filtered and ranked based on your configured parameters
3. The system selects the best signals based on your criteria
4. Trades are executed with proper position sizing and risk management
5. The system monitors positions and manages risk

### Starting Automated Trading

To start automated trading:

1. Make sure your settings are properly configured
2. Go to the Dashboard
3. Click the "Start" button in the Auto Trading Status card

### Stopping Automated Trading

To stop automated trading:

1. Go to the Dashboard
2. Click the "Stop" button in the Auto Trading Status card

### Circuit Breaker

The circuit breaker is a safety mechanism that stops automated trading when certain risk thresholds are exceeded:

- **Daily Loss**: If the portfolio loses more than the configured percentage in a day
- **Max Drawdown**: If the portfolio drawdown exceeds the configured percentage

If the circuit breaker is triggered, automated trading will stop. You can reset it by clicking the "Reset Circuit Breaker" button after addressing the issue.

## Settings Configuration

The settings page allows you to configure various aspects of the system.

### API Settings

- **API Key**: Your Alpaca API key
- **API Secret**: Your Alpaca API secret
- **Paper Trading**: Whether to use paper trading (recommended for testing)

### Trading Parameters

- **Max Position Size**: Maximum position size as percentage of portfolio
- **Max Positions**: Maximum number of open positions
- **Min Confidence**: Minimum confidence threshold for signals

### Risk Management

- **Stop Loss %**: Default stop loss percentage
- **Take Profit %**: Default take profit percentage
- **Circuit Breaker Daily Loss**: Daily loss percentage that triggers circuit breaker
- **Circuit Breaker Max Drawdown**: Maximum drawdown percentage that triggers circuit breaker

### Signal Evaluation

- **Min Signal Age**: Minimum age of signal before trading
- **Max Signal Age**: Maximum age of signal to consider
- **Max Sector Exposure**: Maximum exposure per sector

### Preferred Signal Types

Select the types of signals you want to prioritize:
- Insider Buy
- Earnings Beat
- Analyst Upgrade
- Price Target Increase
- Institutional Buying

## Performance Analysis

The system provides comprehensive performance analysis tools to help you evaluate your trading strategy.

### Portfolio Performance

The portfolio performance chart and metrics show how your portfolio has performed over time:

- **Total Return**: Overall return since inception
- **Daily Return**: Average daily return
- **Annualized Return**: Return annualized
- **Volatility**: Portfolio volatility
- **Sharpe Ratio**: Risk-adjusted return
- **Sortino Ratio**: Downside risk-adjusted return
- **Max Drawdown**: Maximum peak-to-trough decline
- **Win Rate**: Percentage of winning trades
- **Profit Factor**: Gross profit divided by gross loss

### Signal Performance

The signal performance analysis shows how different types of signals have performed:

- **Count**: Number of signals
- **Win Rate**: Percentage of winning signals
- **Avg Return**: Average return per signal
- **Max Return**: Maximum return
- **Min Return**: Minimum return
- **Sharpe Ratio**: Risk-adjusted return
- **Profit Factor**: Gross profit divided by gross loss

### Sector Performance

The sector performance analysis shows how different sectors have performed:

- **Count**: Number of trades
- **Win Rate**: Percentage of winning trades
- **Avg Return**: Average return per trade
- **Total Profit/Loss**: Total profit or loss
- **Weight**: Portfolio weight

## Troubleshooting

### Common Issues

#### API Connection Issues

If you're having trouble connecting to the Alpaca API:

1. Check that your API key and secret are correct
2. Make sure you're using the correct API endpoint (paper trading vs live trading)
3. Check your internet connection
4. Verify that Alpaca's services are operational

#### Automated Trading Not Starting

If automated trading won't start:

1. Check that your API credentials are correct
2. Make sure the market is open
3. Verify that the circuit breaker is not triggered
4. Check the logs for any errors

#### Orders Not Executing

If orders are not executing:

1. Check that you have sufficient buying power
2. Verify that the symbol is valid and tradable
3. Make sure the market is open
4. Check for any restrictions on your account

### Logs

The system logs are stored in the `logs` directory:

- `trades.log`: Trading activity
- `performance.log`: Performance metrics
- `errors.log`: Error messages
- `api.log`: API requests

## FAQ

### General Questions

**Q: Is this system suitable for beginners?**
A: Yes, the system is designed to be user-friendly for beginners while providing advanced features for experienced traders.

**Q: Can I use this system with a live trading account?**
A: While the system supports live trading, we strongly recommend using paper trading for testing and evaluation before using real money.

**Q: How much money do I need to start?**
A: Since this is a paper trading system, you don't need any real money. Alpaca paper trading accounts start with $100,000 of virtual money.

### Technical Questions

**Q: What programming language is the system built with?**
A: The system is built with Python using FastAPI for the backend and Bootstrap/JavaScript for the frontend.

**Q: Can I customize the system?**
A: Yes, the system is open-source and modular, making it easy to customize and extend.

**Q: How do I update the system?**
A: You can update the system by pulling the latest changes from the repository and restarting the application.

### Trading Questions

**Q: What types of orders does the system support?**
A: The system supports market, limit, stop, and stop-limit orders.

**Q: How does the system manage risk?**
A: The system includes professional-grade risk management features such as position sizing, stop-loss orders, take-profit orders, and circuit breakers.

**Q: How are signals evaluated?**
A: Signals are evaluated based on confidence score, signal age, signal type, market cap, and sector diversification.
