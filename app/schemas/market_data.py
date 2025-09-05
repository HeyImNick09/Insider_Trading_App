"""
Pydantic schemas for market data
"""
from datetime import datetime
from typing import Optional, Dict, Any, List

from pydantic import BaseModel, Field


# Base schemas
class MarketDataSourceBase(BaseModel):
    """Base schema for market data source"""
    name: str
    source_type: str
    base_url: Optional[str] = None
    websocket_url: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class MarketDataSubscriptionBase(BaseModel):
    """Base schema for market data subscription"""
    data_source_id: str
    symbol: str
    data_type: str
    frequency: Optional[str] = None
    is_active: bool = True


class QuoteBase(BaseModel):
    """Base schema for quote data"""
    symbol: str
    bid_price: float
    ask_price: float
    bid_size: int
    ask_size: int
    timestamp: datetime
    source: str
    source_timestamp: Optional[datetime] = None


class TradeBase(BaseModel):
    """Base schema for trade data"""
    symbol: str
    price: float
    size: int
    exchange: Optional[str] = None
    timestamp: datetime
    source: str
    source_timestamp: Optional[datetime] = None


class BarBase(BaseModel):
    """Base schema for bar/candle data"""
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    timestamp: datetime
    frequency: str
    source: str
    source_timestamp: Optional[datetime] = None


# Create schemas
class MarketDataSourceCreate(MarketDataSourceBase):
    """Schema for creating a market data source"""
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class MarketDataSubscriptionCreate(MarketDataSubscriptionBase):
    """Schema for creating a market data subscription"""
    pass


# Update schemas
class MarketDataSourceUpdate(BaseModel):
    """Schema for updating a market data source"""
    name: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    base_url: Optional[str] = None
    websocket_url: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class MarketDataSubscriptionUpdate(BaseModel):
    """Schema for updating a market data subscription"""
    data_type: Optional[str] = None
    frequency: Optional[str] = None
    is_active: Optional[bool] = None


# DB schemas
class MarketDataSourceInDB(MarketDataSourceBase):
    """Schema for market data source in DB"""
    id: str
    status: str
    is_connected: bool
    last_connected_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class MarketDataSubscriptionInDB(MarketDataSubscriptionBase):
    """Schema for market data subscription in DB"""
    id: str
    user_id: int
    created_at: datetime
    updated_at: datetime
    last_data_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class QuoteInDB(QuoteBase):
    """Schema for quote in DB"""
    id: str
    created_at: datetime

    class Config:
        orm_mode = True


class TradeInDB(TradeBase):
    """Schema for trade in DB"""
    id: str
    created_at: datetime

    class Config:
        orm_mode = True


class BarInDB(BarBase):
    """Schema for bar/candle in DB"""
    id: str
    created_at: datetime

    class Config:
        orm_mode = True


# Response schemas
class MarketDataSource(MarketDataSourceInDB):
    """Schema for market data source response"""
    pass


class MarketDataSubscription(MarketDataSubscriptionInDB):
    """Schema for market data subscription response"""
    data_source: MarketDataSource

    class Config:
        orm_mode = True


class Quote(QuoteInDB):
    """Schema for quote response"""
    pass


class Trade(TradeInDB):
    """Schema for trade response"""
    pass


class Bar(BarInDB):
    """Schema for bar/candle response"""
    pass


# List response schemas
class MarketDataSourceList(BaseModel):
    """Schema for list of market data sources"""
    items: List[MarketDataSource]
    total: int


class MarketDataSubscriptionList(BaseModel):
    """Schema for list of market data subscriptions"""
    items: List[MarketDataSubscription]
    total: int


class QuoteList(BaseModel):
    """Schema for list of quotes"""
    items: List[Quote]
    total: int


class TradeList(BaseModel):
    """Schema for list of trades"""
    items: List[Trade]
    total: int


class BarList(BaseModel):
    """Schema for list of bars/candles"""
    items: List[Bar]
    total: int
