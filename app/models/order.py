"""
SQLAlchemy models for orders
"""
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Float, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.db.base_class import Base


class Order(Base):
    """
    Order model
    """
    __tablename__ = "orders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    trading_account_id = Column(UUID(as_uuid=True), ForeignKey("trading_accounts.id"), nullable=False, index=True)
    
    # Order details
    external_id = Column(String, nullable=True, index=True)  # ID from broker
    client_order_id = Column(String, nullable=True, index=True)  # Client-generated ID
    symbol = Column(String, nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    filled_quantity = Column(Float, nullable=False, default=0)
    side = Column(String, nullable=False)  # buy, sell
    order_type = Column(String, nullable=False)  # market, limit, stop, stop_limit
    time_in_force = Column(String, nullable=False)  # day, gtc, ioc, fok
    limit_price = Column(Float, nullable=True)
    stop_price = Column(Float, nullable=True)
    status = Column(String, nullable=False, index=True)  # new, filled, partially_filled, canceled, rejected, etc.
    average_price = Column(Float, nullable=True)
    
    # Strategy information
    strategy_id = Column(UUID(as_uuid=True), ForeignKey("strategies.id"), nullable=True, index=True)
    signal_id = Column(UUID(as_uuid=True), ForeignKey("signals.id"), nullable=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_update = Column(DateTime, nullable=True)  # Last update from broker
    
    # Additional data
    metadata = Column(JSON, nullable=True)
