# API Integration Documentation

## Overview

This document outlines how the original API endpoints (`/app/api/endpoints/`) and the new v1 broker API endpoints (`/app/api/v1/endpoints/`) are integrated within the Insider Trading Application. Both API sets are fully functional and work together to provide a comprehensive trading platform.

## API Structure

The application uses a hierarchical API structure:

```
/api
├── endpoints/           # Original API endpoints
│   ├── analytics.py
│   ├── auth.py
│   ├── filings.py
│   ├── ml.py
│   ├── notifications.py
│   ├── predictions.py
│   ├── risk_management.py
│   ├── trades.py
│   └── users.py
└── v1/                  # New v1 broker API endpoints
    └── endpoints/
        ├── accounts.py
        ├── anomalies.py
        ├── anomaly_notifications.py
        ├── audit.py
        ├── backup.py
        ├── brokers.py
        ├── data_retention.py
        ├── errors.py
        ├── experiments.py
        ├── feedback.py
        ├── health.py
        ├── market_data.py
        ├── metrics.py
        ├── ml.py
        ├── monitoring.py
        ├── orders.py
        ├── positions.py
        ├── users.py
        └── webhooks.py
```

## Integration Method

Both API sets are integrated through the main router in `app/api/api.py`:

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

# Trading platform integration endpoints
v1_router.include_router(brokers.router, prefix="/brokers", tags=["brokers"])
v1_router.include_router(accounts.router, prefix="/accounts", tags=["accounts"])
v1_router.include_router(positions.router, prefix="/positions", tags=["positions"])
v1_router.include_router(orders.router, prefix="/orders", tags=["orders"])

api_router.include_router(v1_router)
```

This creates the following URL structure:
- Original endpoints: `/api/[endpoint]`
- New v1 endpoints: `/api/v1/[endpoint]`

## Endpoint Mapping

### Original API Endpoints

| Endpoint | Description | URL Pattern |
|----------|-------------|------------|
| Authentication | User authentication | `/api/auth/*` |
| Users | User management | `/api/users/*` |
| Filings | SEC filing data | `/api/filings/*` |
| Trades | Insider trade data | `/api/trades/*` |
| Analytics | Trading analytics | `/api/analytics/*` |
| Notifications | User notifications | `/api/notifications/*` |
| Predictions | Trading predictions | `/api/predictions/*` |
| Risk Management | Risk management | `/api/risk-management/*` |

### New V1 Broker API Endpoints

| Endpoint | Description | URL Pattern |
|----------|-------------|------------|
| Brokers | Broker management | `/api/v1/brokers/*` |
| Accounts | Trading accounts | `/api/v1/accounts/*` |
| Positions | Trading positions | `/api/v1/positions/*` |
| Orders | Order management | `/api/v1/orders/*` |
| Market Data | Market data access | `/api/v1/market-data/*` |
| Health | System health checks | `/api/v1/health/*` |
| Metrics | System metrics | `/api/v1/metrics/*` |

## Authentication

Both API sets use the same authentication system:

1. The original endpoints use `app.api.deps.get_current_active_user`
2. The v1 endpoints use `app.core.security.get_current_active_user`

Both functions provide the same functionality, ensuring a consistent authentication experience across all endpoints.

## Data Flow

The application follows this data flow pattern:

1. **Frontend** makes requests to both API sets
2. **API Layer** (both original and v1) processes requests
3. **Service Layer** handles business logic
4. **Data Layer** interacts with databases and external services

## Testing

All endpoints can be tested via the Swagger UI at `http://localhost:8000/docs`.

## Best Practices for Using Both API Sets

1. **Use v1 Broker APIs for Trading Operations**:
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
   - Both API sets use consistent error formats
   - Check status codes and error messages for troubleshooting

## Conclusion

The original API endpoints and the new v1 broker API endpoints are fully integrated and work together seamlessly. This integration provides a comprehensive trading platform that combines insider trading analysis with broker integration capabilities.
