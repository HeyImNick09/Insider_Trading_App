"""
Main API router that includes all endpoint routers
"""
from fastapi import APIRouter

from app.api.endpoints import filings, trades, analytics, users, auth, notifications, predictions, risk_management
from app.api.v1.endpoints import (
    anomalies, anomaly_notifications, health, metrics, ml, data_retention, 
    backup, audit, monitoring, errors, feedback, experiments,
    brokers, accounts, positions, orders
)

api_router = APIRouter()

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
