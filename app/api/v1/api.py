"""
API v1 router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, users, brokers, trading_accounts, orders, positions, market_data
)


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(brokers.router, prefix="/brokers", tags=["brokers"])
api_router.include_router(trading_accounts.router, prefix="/trading-accounts", tags=["trading_accounts"])
api_router.include_router(orders.router, prefix="/orders", tags=["orders"])
api_router.include_router(positions.router, prefix="/positions", tags=["positions"])
api_router.include_router(market_data.router, prefix="/market-data", tags=["market_data"])
