"""
SQLAlchemy models for market data
"""
from datetime import datetime
from enum import Enum
from typing import Dict, Any, Optional, List

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON, Boolean, Index
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class DataSourceType(str, Enum):
    """Supported market data source types"""
    ALPACA = "alpaca"
    POLYGON = "polygon"
    YAHOO = "yahoo"
    IEX = "iex"
    FINNHUB = "finnhub"
    TRADIER = "tradier"
    CUSTOM = "custom"


class DataSourceStatus(str, Enum):
    """Market data source status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"


class DataFrequency(str, Enum):
    """Market data frequency"""
    TICK = "tick"
    SECOND = "second"
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


class MarketDataSource(Base):
    """Market data source model"""
    
    __tablename__ = "market_data_sources"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    source_type = Column(String, nullable=False)
    status = Column(String, nullable=False, default=DataSourceStatus.INACTIVE)
    
    # API credentials and configuration
    api_key = Column(String, nullable=True)
    api_secret = Column(String, nullable=True)
    base_url = Column(String, nullable=True)
    websocket_url = Column(String, nullable=True)
    config = Column(JSON, nullable=True)
    
    # Connection status
    is_connected = Column(Boolean, default=False)
    last_connected_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("MarketDataSubscription", back_populates="data_source", cascade="all, delete-orphan")


class MarketDataSubscription(Base):
    """Market data subscription model"""
    
    __tablename__ = "market_data_subscriptions"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    data_source_id = Column(String, ForeignKey("market_data_sources.id"), nullable=False)
    
    # Subscription details
    symbol = Column(String, nullable=False, index=True)
    data_type = Column(String, nullable=False)  # quotes, trades, bars, etc.
    frequency = Column(String, nullable=True)  # For bars: 1m, 5m, 1h, 1d, etc.
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_data_at = Column(DateTime, nullable=True)
    
    # Relationships
    data_source = relationship("MarketDataSource", back_populates="subscriptions")
    user = relationship("User", back_populates="market_data_subscriptions")
    
    # Indexes for faster queries
    __table_args__ = (
        Index("ix_market_data_subscriptions_user_symbol", "user_id", "symbol"),
    )


class Quote(Base):
    """Market quote data model"""
    
    __tablename__ = "quotes"
    
    id = Column(String, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    
    # Quote data
    bid_price = Column(Float, nullable=False)
    ask_price = Column(Float, nullable=False)
    bid_size = Column(Integer, nullable=False)
    ask_size = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Source information
    source = Column(String, nullable=False)
    source_timestamp = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Indexes for faster queries
    __table_args__ = (
        Index("ix_quotes_symbol_timestamp", "symbol", "timestamp"),
    )


class Trade(Base):
    """Market trade data model"""
    
    __tablename__ = "trades"
    
    id = Column(String, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    
    # Trade data
    price = Column(Float, nullable=False)
    size = Column(Integer, nullable=False)
    exchange = Column(String, nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Source information
    source = Column(String, nullable=False)
    source_timestamp = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Indexes for faster queries
    __table_args__ = (
        Index("ix_trades_symbol_timestamp", "symbol", "timestamp"),
    )


class Bar(Base):
    """Market bar/candle data model"""
    
    __tablename__ = "bars"
    
    id = Column(String, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    
    # Bar data
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Bar metadata
    frequency = Column(String, nullable=False)  # 1m, 5m, 1h, 1d, etc.
    
    # Source information
    source = Column(String, nullable=False)
    source_timestamp = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Indexes for faster queries
    __table_args__ = (
        Index("ix_bars_symbol_timestamp", "symbol", "timestamp"),
        Index("ix_bars_symbol_frequency_timestamp", "symbol", "frequency", "timestamp"),
    )
