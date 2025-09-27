# Insider Trading Application API Structure

## Overview

This document outlines the complete API structure for the Insider Trading Application, showing how both the original API endpoints and the new v1 broker API endpoints are integrated.

## API Structure

The application uses a hierarchical API structure with all endpoints mounted under the `/api` prefix:

```
/api
├── analytics/                # Analytics API
├── auth/                     # Authentication API
├── filings/                  # SEC Filings API
├── ml/                       # Machine Learning API
├── notifications/            # Notifications API
├── predictions/              # Trading Predictions API
├── risk-management/          # Risk Management API
├── trades/                   # Insider Trades API
├── users/                    # User Management API
└── v1/                       # V1 API endpoints
    ├── auth/                 # V1 Authentication API
    ├── broker/               # Broker Management API
    ├── broker-status/        # Broker Status API
    ├── paper-trading/        # Paper Trading API
    ├── risk/                 # Risk Management API
    └── signals/              # Trading Signals API
```

## Original API Endpoints

| Endpoint | Description | URL Pattern |
|----------|-------------|------------|
| Analytics API | Trading analytics | `/api/analytics/*` |
| Authentication API | User authentication | `/api/auth/*` |
| Filings API | SEC filing data | `/api/filings/*` |
| Machine Learning API | ML models and predictions | `/api/ml/*` |
| Notifications API | User notifications | `/api/notifications/*` |
| Predictions API | Trading predictions | `/api/predictions/*` |
| Risk Management API | Risk management | `/api/risk-management/*` |
| Trades API | Insider trade data | `/api/trades/*` |
| Users API | User management | `/api/users/*` |

## V1 API Endpoints

| Endpoint | Description | URL Pattern |
|----------|-------------|------------|
| V1 Authentication API | Enhanced authentication | `/api/v1/auth/*` |
| Broker API | Broker management | `/api/v1/broker/*` |
| Broker Status API | Broker status monitoring | `/api/v1/broker-status/*` |
| Paper Trading API | Paper trading operations | `/api/v1/paper-trading/*` |
| Risk API | Enhanced risk management | `/api/v1/risk/*` |
| Signals API | Trading signals | `/api/v1/signals/*` |

## Paper Trading API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/paper-trading/status` | Get connection status |
| GET | `/api/v1/paper-trading/account` | Get account information |
| GET | `/api/v1/paper-trading/positions` | Get open positions |
| GET | `/api/v1/paper-trading/orders` | Get orders |
| POST | `/api/v1/paper-trading/orders` | Place a new order |
| GET | `/api/v1/paper-trading/performance` | Get portfolio performance |
| GET | `/api/v1/paper-trading/auto-trading/status` | Get auto-trading status |

## Signal Filtering API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/signals/` | Get trading signals |
| POST | `/api/v1/signals/filter` | Filter trading signals |
| GET | `/api/v1/signals/types` | Get signal types |
| GET | `/api/v1/signals/sectors` | Get sectors |
| GET | `/api/v1/signals/symbols` | Get symbols |
| GET | `/api/v1/signals/performance` | Get signal performance metrics |

## Risk Management API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/risk/reset/daily` | Reset daily metrics |
| POST | `/api/v1/risk/reset/weekly` | Reset weekly metrics |
| POST | `/api/v1/risk/reset/monthly` | Reset monthly metrics |
| PUT | `/api/v1/risk/config` | Update risk management configuration |

## Integration Method

All API endpoints are integrated through a unified API router in the main application:

1. Original endpoints are mounted directly under `/api/`
2. V1 endpoints are mounted under `/api/v1/`
3. All endpoints are accessible via the Swagger UI at `/api/docs`

## Authentication

Both API sets use the same authentication system:

1. API Key authentication for testing
2. OAuth2 with JWT tokens for production

## Best Practices for Using the API

1. **Use V1 Broker APIs for Trading Operations**:
   - Account management
   - Order placement
   - Position tracking
   - Market data access

2. **Use Original APIs for Insider Trading Analysis**:
   - SEC filing analysis
   - Insider trade tracking
   - Trading predictions
   - Risk management

3. **Authentication**:
   - Use the same authentication token for both API sets
   - Ensure proper permissions for each endpoint

4. **Error Handling**:
   - Check status codes and error messages for troubleshooting
   - Use appropriate error handling in client applications
