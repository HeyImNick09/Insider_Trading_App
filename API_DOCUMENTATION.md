# Insider Trading Application API Documentation

## Overview

This document provides comprehensive documentation for the Insider Trading Application API, which includes both the original API endpoints and the v1 API endpoints. All endpoints are properly integrated and functional.

## API Structure

The application uses a hierarchical API structure with all endpoints mounted under the `/api` prefix:

```
/api
├── auth/                     # Authentication API
├── users/                    # User Management API
├── filings/                  # SEC Filings API
├── trades/                   # Insider Trades API
├── analytics/                # Analytics API
├── notifications/            # Notifications API
├── predictions/              # Trading Predictions API
├── risk-management/          # Risk Management API
├── ml/                       # Machine Learning API
└── v1/                       # V1 API endpoints
    ├── anomalies/            # Anomalies API
    ├── anomaly-notifications/ # Anomaly Notifications API
    ├── health/               # Health API
    ├── metrics/              # Metrics API
    ├── ml/                   # V1 Machine Learning API
    ├── data-retention/       # Data Retention API
    ├── backup/               # Backup API
    ├── audit/                # Audit API
    ├── monitoring/           # Monitoring API
    ├── errors/               # Errors API
    ├── feedback/             # Feedback API
    ├── experiments/          # Experiments API
    ├── brokers/              # Brokers API
    ├── accounts/             # Accounts API
    ├── positions/            # Positions API
    ├── orders/               # Orders API
    ├── paper-trading/        # Paper Trading API
    ├── signals/              # Trading Signals API
    └── risk/                 # V1 Risk Management API
```

## Authentication

Most endpoints require authentication. The API supports two authentication methods:

1. **API Key Authentication**: For testing purposes
   - Header: `X-API-Key: your_api_key`

2. **OAuth2 with JWT**: For production use
   - Obtain a token: `POST /api/auth/token`
   - Use the token: `Authorization: Bearer your_token`

## Original API Endpoints

### Authentication API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| POST | `/api/auth/token` | Get access token | No |

### Users API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/users/` | Get all users | Yes |
| GET | `/api/users/{user_id}` | Get user by ID | Yes |
| POST | `/api/users/` | Create new user | Yes |
| PUT | `/api/users/{user_id}` | Update user | Yes |
| DELETE | `/api/users/{user_id}` | Delete user | Yes |

### Filings API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/filings/` | Get all filings | Yes |
| GET | `/api/filings/{filing_id}` | Get filing by ID | Yes |
| POST | `/api/filings/` | Create new filing | Yes |

### Trades API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/trades/` | Get all trades | Yes |
| GET | `/api/trades/{trade_id}` | Get trade by ID | Yes |
| POST | `/api/trades/` | Create new trade | Yes |
| PUT | `/api/trades/{trade_id}` | Update trade | Yes |
| DELETE | `/api/trades/{trade_id}` | Delete trade | Yes |
| GET | `/api/trades/details` | Get detailed trades | Yes |
| GET | `/api/trades/sector-summary` | Get sector summary | Yes |

### Analytics API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/analytics/` | Get analytics overview | Yes |
| GET | `/api/analytics/performance` | Get performance metrics | Yes |
| GET | `/api/analytics/signals` | Get signal analytics | Yes |

### Notifications API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/notifications/` | Get all notifications | Yes |
| GET | `/api/notifications/{notification_id}` | Get notification by ID | Yes |
| POST | `/api/notifications/` | Create new notification | Yes |
| PUT | `/api/notifications/{notification_id}/read` | Mark notification as read | Yes |
| DELETE | `/api/notifications/{notification_id}` | Delete notification | Yes |

### Predictions API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/predictions/` | Get all predictions | Yes |
| GET | `/api/predictions/{prediction_id}` | Get prediction by ID | Yes |
| POST | `/api/predictions/` | Create new prediction | Yes |

### Risk Management API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/risk-management/` | Get risk management settings | Yes |
| PUT | `/api/risk-management/` | Update risk management settings | Yes |
| GET | `/api/risk-management/exposure` | Get current exposure | Yes |
| GET | `/api/risk-management/limits` | Get risk limits | Yes |

### Machine Learning API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/ml/` | Get all ML models | Yes |
| GET | `/api/ml/{model_id}` | Get ML model by ID | Yes |
| POST | `/api/ml/train` | Train ML model | Yes |
| GET | `/api/ml/predictions` | Get ML predictions | Yes |

## V1 API Endpoints

### Health API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/health/` | Get system health status | No |

### Metrics API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/metrics/` | Get system metrics | Yes |

### Brokers API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/brokers/` | Get all brokers | Yes |
| GET | `/api/v1/brokers/{broker_id}` | Get broker by ID | Yes |
| POST | `/api/v1/brokers/` | Create new broker connection | Yes |
| PUT | `/api/v1/brokers/{broker_id}` | Update broker connection | Yes |
| DELETE | `/api/v1/brokers/{broker_id}` | Delete broker connection | Yes |

### Accounts API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/accounts/` | Get all accounts | Yes |
| GET | `/api/v1/accounts/{account_id}` | Get account by ID | Yes |
| POST | `/api/v1/accounts/` | Create new account | Yes |
| PUT | `/api/v1/accounts/{account_id}` | Update account | Yes |
| DELETE | `/api/v1/accounts/{account_id}` | Delete account | Yes |

### Positions API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/positions/` | Get all positions | Yes |
| GET | `/api/v1/positions/{position_id}` | Get position by ID | Yes |
| GET | `/api/v1/positions/by-symbol/{symbol}` | Get positions by symbol | Yes |

### Orders API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/orders/` | Get all orders | Yes |
| GET | `/api/v1/orders/{order_id}` | Get order by ID | Yes |
| POST | `/api/v1/orders/` | Create new order | Yes |
| PUT | `/api/v1/orders/{order_id}` | Update order | Yes |
| DELETE | `/api/v1/orders/{order_id}` | Cancel order | Yes |

### Paper Trading API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/paper-trading/status` | Get connection status | No |
| GET | `/api/v1/paper-trading/account` | Get account information | Yes |
| GET | `/api/v1/paper-trading/positions` | Get open positions | Yes |
| GET | `/api/v1/paper-trading/orders` | Get orders | Yes |
| POST | `/api/v1/paper-trading/orders` | Place a new order | Yes |
| GET | `/api/v1/paper-trading/performance` | Get portfolio performance | Yes |
| GET | `/api/v1/paper-trading/auto-trading/status` | Get auto-trading status | Yes |

### Trading Signals API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| GET | `/api/v1/signals/` | Get trading signals | Yes |
| POST | `/api/v1/signals/filter` | Filter trading signals | Yes |
| GET | `/api/v1/signals/types` | Get signal types | Yes |
| GET | `/api/v1/signals/sectors` | Get sectors | Yes |
| GET | `/api/v1/signals/symbols` | Get symbols | Yes |
| GET | `/api/v1/signals/performance` | Get signal performance metrics | Yes |

### Risk API

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| POST | `/api/v1/risk/reset/daily` | Reset daily metrics | Yes |
| POST | `/api/v1/risk/reset/weekly` | Reset weekly metrics | Yes |
| POST | `/api/v1/risk/reset/monthly` | Reset monthly metrics | Yes |
| PUT | `/api/v1/risk/config` | Update risk management configuration | Yes |

## Integration Method

All API endpoints are integrated through a unified API router in the main application:

```python
# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(filings.router, prefix="/filings", tags=["filings"])
api_router.include_router(trades.router, prefix="/trades", tags=["trades"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(risk_management.router, prefix="/risk-management", tags=["risk-management"])
api_router.include_router(ml.router, prefix="/ml", tags=["machine-learning"])

# Include v1 API endpoints
v1_router = APIRouter(prefix="/v1")
v1_router.include_router(anomalies.router, prefix="/anomalies", tags=["anomalies"])
v1_router.include_router(anomaly_notifications.router, prefix="/anomaly-notifications", tags=["anomaly-notifications"])
v1_router.include_router(health.router, prefix="/health", tags=["health"])
v1_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
v1_router.include_router(ml.router, prefix="/ml", tags=["machine-learning"])
v1_router.include_router(data_retention.router, prefix="/data-retention", tags=["data-retention"])
v1_router.include_router(backup.router, prefix="/backup", tags=["backup"])
v1_router.include_router(audit.router, prefix="/audit", tags=["audit"])
v1_router.include_router(monitoring.router, prefix="/monitoring", tags=["monitoring"])
v1_router.include_router(errors.router, prefix="/errors", tags=["errors"])
v1_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
v1_router.include_router(experiments.router, prefix="/experiments", tags=["experiments"])
v1_router.include_router(brokers.router, prefix="/brokers", tags=["brokers"])
v1_router.include_router(accounts.router, prefix="/accounts", tags=["accounts"])
v1_router.include_router(positions.router, prefix="/positions", tags=["positions"])
v1_router.include_router(orders.router, prefix="/orders", tags=["orders"])

api_router.include_router(v1_router)
```

## Best Practices for Using the API

1. **Authentication**: Always include the appropriate authentication headers for protected endpoints.
2. **Error Handling**: Check status codes and error messages for troubleshooting.
3. **Rate Limiting**: Be mindful of rate limits to avoid being throttled.
4. **Pagination**: Use pagination parameters (`limit` and `offset`) for endpoints that return large datasets.
5. **Filtering**: Use filtering parameters to narrow down results and improve performance.

## Testing the API

You can test the API using the provided test script:

```bash
python test_app_api_endpoints.py
```

Or using the simplified test server:

```bash
python test_api_server.py
```

## Swagger UI

The API documentation is also available via Swagger UI at `/docs` when the server is running.
