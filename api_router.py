"""
Main API router for Insider Trading Application.
This file integrates all API endpoints from both original and v1 structures.
"""
from fastapi import APIRouter

# Import original API endpoints
from app.api.endpoints import analytics, auth as app_auth, filings, ml as app_ml
from app.api.endpoints import notifications, predictions, risk_management, trades, users as app_users

# Import v1 API endpoints
from app.api.v1.endpoints import (
    accounts, anomalies, anomaly_notifications, audit, backup, brokers, 
    data_retention, errors, experiments, feedback, health, market_data, 
    metrics, ml as v1_ml, monitoring, orders, positions, users as v1_users, webhooks
)

# Import current API routers
from auth_api import router as auth_router
from broker_status_api import router as status_router
from broker_api_enhanced import router as broker_router
from risk_management_api import router as risk_router
from signal_filtering_api import router as signals_router
from alpaca_integration.api.routes import router as alpaca_router

# Create main API router
api_router = APIRouter()

# Include original API endpoints with proper prefixes
api_router.include_router(app_auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(app_users.router, prefix="/users", tags=["users"])
api_router.include_router(filings.router, prefix="/filings", tags=["filings"])
api_router.include_router(trades.router, prefix="/trades", tags=["trades"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(risk_management.router, prefix="/risk-management", tags=["risk-management"])
api_router.include_router(app_ml.router, prefix="/ml", tags=["machine-learning"])

# Include v1 API endpoints with proper prefixes
v1_router = APIRouter(prefix="/v1")
v1_router.include_router(anomalies.router, prefix="/anomalies", tags=["anomalies"])
v1_router.include_router(anomaly_notifications.router, prefix="/anomaly-notifications", tags=["anomaly-notifications"])
v1_router.include_router(health.router, prefix="/health", tags=["health"])
v1_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
v1_router.include_router(v1_ml.router, prefix="/ml", tags=["v1-machine-learning"])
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
v1_router.include_router(market_data.router, prefix="/market-data", tags=["market-data"])
v1_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])

# Include v1 router in main router
api_router.include_router(v1_router)

# Include current API routers
# Note: These are kept for backward compatibility and will be properly integrated
api_router.include_router(auth_router)
api_router.include_router(status_router)
api_router.include_router(broker_router)
api_router.include_router(risk_router)
api_router.include_router(signals_router)
api_router.include_router(alpaca_router)
