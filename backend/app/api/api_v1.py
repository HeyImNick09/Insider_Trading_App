from fastapi import APIRouter

from app.api.endpoints import (
    health,
    users,
    auth,
    trades,
    filings,
    companies,
    insiders,
    notifications,
    analytics,
    visualization
)

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(trades.router, prefix="/trades", tags=["trades"])
api_router.include_router(filings.router, prefix="/filings", tags=["filings"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
api_router.include_router(insiders.router, prefix="/insiders", tags=["insiders"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(visualization.router, prefix="/visualization", tags=["visualization"])
