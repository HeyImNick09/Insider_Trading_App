# API Integration Guide for Insider Trading Application

## Overview

This guide documents the process of integrating and testing the Alpaca Paper Trading API and Signal Filtering API in the Insider Trading Application. The application provides a unified interface for trading based on insider trading signals, with robust risk management features.

## API Structure

The application exposes two main API groups:

### 1. Alpaca Paper Trading API (`/api/v1/paper-trading`)

This API provides access to Alpaca's paper trading functionality, allowing users to:
- Check account status and balances
- View and manage positions
- Place and manage orders
- Track performance metrics
- Control automated trading features

### 2. Signal Filtering API (`/api/v1/signals`)

This API provides access to insider trading signals, allowing users to:
- View all available signals
- Filter signals based on various criteria
- Get signal types, sectors, and symbols
- Track signal performance metrics

## Authentication

Both APIs use API key authentication:

1. **API Key Header**: All requests (except public endpoints) require an `X-API-Key` header
2. **Test API Key**: For testing, use the API key `test_api_key`
3. **Production API Keys**: For production, generate API keys through the Alpaca dashboard

## Mock Data for Testing

The application includes mock data for testing purposes:

1. **Mock Account Data**: Simulates Alpaca account information
2. **Mock Positions Data**: Simulates open positions
3. **Mock Orders Data**: Simulates order placement and management
4. **Mock Signals Data**: Simulates insider trading signals

## API Endpoints

### Alpaca Paper Trading API

| Endpoint | Method | Description | Authentication |
|----------|--------|-------------|----------------|
| `/api/v1/paper-trading/status` | GET | Get connection status | No |
| `/api/v1/paper-trading/account` | GET | Get account information | Yes |
| `/api/v1/paper-trading/positions` | GET | Get open positions | Yes |
| `/api/v1/paper-trading/orders` | GET | Get orders | Yes |
| `/api/v1/paper-trading/orders` | POST | Place a new order | Yes |
| `/api/v1/paper-trading/orders/{order_id}` | DELETE | Cancel an order | Yes |
| `/api/v1/paper-trading/performance` | GET | Get portfolio performance | Yes |
| `/api/v1/paper-trading/auto-trading/status` | GET | Get auto-trading status | Yes |
| `/api/v1/paper-trading/auto-trading/start` | POST | Start auto-trading | Yes |
| `/api/v1/paper-trading/auto-trading/stop` | POST | Stop auto-trading | Yes |
| `/api/v1/paper-trading/auto-trading/reset-circuit-breaker` | POST | Reset circuit breaker | Yes |
| `/api/v1/paper-trading/signals` | POST | Process a trading signal | Yes |

### Signal Filtering API

| Endpoint | Method | Description | Authentication |
|----------|--------|-------------|----------------|
| `/api/v1/signals/` | GET | Get all signals | Yes |
| `/api/v1/signals/filter` | POST | Filter signals | Yes |
| `/api/v1/signals/types` | GET | Get signal types | Yes |
| `/api/v1/signals/sectors` | GET | Get sectors | Yes |
| `/api/v1/signals/symbols` | GET | Get symbols | Yes |
| `/api/v1/signals/performance` | GET | Get performance metrics | Yes |

## Integration Process

### 1. Environment Setup

1. Create a `.env` file with the necessary API credentials:
   ```
   # Alpaca API
   ALPACA_API_KEY=your_api_key
   ALPACA_API_SECRET=your_api_secret
   ALPACA_SANDBOX=true
   
   # TD Ameritrade API (optional)
   TD_CLIENT_ID=your_client_id
   TD_REFRESH_TOKEN=your_refresh_token
   ```

2. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```

### 2. API Implementation

1. **Alpaca Connector**: Implement the `AlpacaConnector` class to handle API communication
2. **Signal Filtering**: Implement the signal filtering logic
3. **API Routes**: Define FastAPI routes for all endpoints
4. **Authentication**: Implement API key authentication
5. **Error Handling**: Add robust error handling and fallbacks

### 3. Testing

1. **API Testing Script**: Use the `test_api_endpoints.py` script to test all endpoints
2. **Mock Data**: Use mock data for testing when real credentials aren't available
3. **Frontend Testing**: Test the frontend interaction with the APIs

## Best Practices

1. **Error Handling**: Always include proper error handling in API calls
2. **Authentication**: Use API key authentication for all non-public endpoints
3. **Validation**: Validate all input parameters before processing
4. **Documentation**: Keep API documentation up to date
5. **Testing**: Regularly test all API endpoints

## Troubleshooting

### Common Issues

1. **401 Unauthorized**: Check API key authentication
2. **404 Not Found**: Verify API endpoint path
3. **500 Internal Server Error**: Check server logs for details

### Debugging

1. **Server Logs**: Check `insider_trading_app.log` for detailed error messages
2. **API Testing**: Use the `test_api_endpoints.py` script to identify issues
3. **Mock Data**: Use mock data to test API functionality without real credentials

## Conclusion

The Alpaca Paper Trading API and Signal Filtering API are now fully integrated and tested. The application provides a unified interface for trading based on insider trading signals, with robust risk management features.
