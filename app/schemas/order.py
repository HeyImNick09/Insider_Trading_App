"""
Pydantic schemas for orders
"""
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class OrderBase(BaseModel):
    """
    Base schema for orders
    """
    symbol: str
    quantity: float
    side: str  # buy, sell
    order_type: str  # market, limit, stop, stop_limit
    time_in_force: str  # day, gtc, ioc, fok
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    client_order_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class OrderCreate(OrderBase):
    """
    Schema for creating orders
    """
    trading_account_id: UUID
    strategy_id: Optional[UUID] = None
    signal_id: Optional[UUID] = None


class OrderUpdate(BaseModel):
    """
    Schema for updating orders
    """
    external_id: Optional[str] = None
    status: Optional[str] = None
    filled_quantity: Optional[float] = None
    average_price: Optional[float] = None
    last_update: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


class Order(OrderBase):
    """
    Schema for orders
    """
    id: UUID
    user_id: UUID
    trading_account_id: UUID
    external_id: Optional[str] = None
    status: str
    filled_quantity: float
    average_price: Optional[float] = None
    strategy_id: Optional[UUID] = None
    signal_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    last_update: Optional[datetime] = None

    class Config:
        orm_mode = True


class OrderWithAccount(Order):
    """
    Schema for orders with account information
    """
    account_name: str
    broker_name: str
