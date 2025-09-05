"""
Pydantic schemas for broker connections and trading accounts
"""
from datetime import datetime
from typing import Dict, Any, Optional, List, Union

from pydantic import BaseModel, Field, validator, root_validator

from app.models.broker import (
    BrokerType, BrokerConnectionStatus, 
    AccountType, AccountStatus,
    AssetType, OrderSide, OrderType, OrderStatus, TimeInForce
)


# Broker Connection Schemas
class BrokerConnectionBase(BaseModel):
    """Base schema for broker connection"""
    broker_type: BrokerType
    name: str
    description: Optional[str] = None


class BrokerConnectionCreate(BrokerConnectionBase):
    """Schema for creating a broker connection"""
    credentials: Dict[str, Any]


class BrokerConnectionUpdate(BaseModel):
    """Schema for updating a broker connection"""
    name: Optional[str] = None
    description: Optional[str] = None
    credentials: Optional[Dict[str, Any]] = None
    status: Optional[BrokerConnectionStatus] = None


class BrokerConnectionInDB(BrokerConnectionBase):
    """Schema for broker connection in database"""
    id: str
    user_id: int
    status: BrokerConnectionStatus
    last_connected_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class BrokerConnection(BrokerConnectionInDB):
    """Schema for broker connection response"""
    # Exclude sensitive data
    credentials: Optional[Dict[str, Any]] = None


# Trading Account Schemas
class TradingAccountBase(BaseModel):
    """Base schema for trading account"""
    account_number: str
    account_name: str
    account_type: AccountType = AccountType.CASH
    currency: str = "USD"
    is_paper_trading: bool = False


class TradingAccountCreate(TradingAccountBase):
    """Schema for creating a trading account"""
    broker_connection_id: str
    is_default: bool = False
    details: Optional[Dict[str, Any]] = None


class TradingAccountUpdate(BaseModel):
    """Schema for updating a trading account"""
    account_name: Optional[str] = None
    account_type: Optional[AccountType] = None
    status: Optional[AccountStatus] = None
    is_default: Optional[bool] = None
    details: Optional[Dict[str, Any]] = None


class TradingAccountInDB(TradingAccountBase):
    """Schema for trading account in database"""
    id: str
    broker_connection_id: str
    user_id: int
    status: AccountStatus
    cash_balance: Optional[float] = None
    equity_value: Optional[float] = None
    total_value: Optional[float] = None
    buying_power: Optional[float] = None
    is_default: bool
    details: Optional[Dict[str, Any]] = None
    last_synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class TradingAccount(TradingAccountInDB):
    """Schema for trading account response"""
    pass


# Position Schemas
class PositionBase(BaseModel):
    """Base schema for position"""
    symbol: str
    asset_type: AssetType
    quantity: float


class PositionCreate(PositionBase):
    """Schema for creating a position"""
    trading_account_id: str
    average_entry_price: Optional[float] = None
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    cost_basis: Optional[float] = None
    unrealized_pl: Optional[float] = None
    unrealized_pl_percent: Optional[float] = None
    details: Optional[Dict[str, Any]] = None


class PositionUpdate(BaseModel):
    """Schema for updating a position"""
    quantity: Optional[float] = None
    average_entry_price: Optional[float] = None
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    cost_basis: Optional[float] = None
    unrealized_pl: Optional[float] = None
    unrealized_pl_percent: Optional[float] = None
    details: Optional[Dict[str, Any]] = None


class PositionInDB(PositionBase):
    """Schema for position in database"""
    id: str
    trading_account_id: str
    user_id: int
    average_entry_price: Optional[float] = None
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    cost_basis: Optional[float] = None
    unrealized_pl: Optional[float] = None
    unrealized_pl_percent: Optional[float] = None
    details: Optional[Dict[str, Any]] = None
    last_updated_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Position(PositionInDB):
    """Schema for position response"""
    pass


# Order Schemas
class OrderBase(BaseModel):
    """Base schema for order"""
    symbol: str
    asset_type: AssetType
    side: OrderSide
    type: OrderType
    quantity: float
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: TimeInForce = TimeInForce.DAY


class OrderCreate(OrderBase):
    """Schema for creating an order"""
    trading_account_id: str
    details: Optional[Dict[str, Any]] = None

    @root_validator
    def validate_price_fields(cls, values):
        """Validate price fields based on order type"""
        order_type = values.get("type")
        limit_price = values.get("limit_price")
        stop_price = values.get("stop_price")
        
        if order_type == OrderType.LIMIT and limit_price is None:
            raise ValueError("Limit price is required for limit orders")
        
        if order_type == OrderType.STOP and stop_price is None:
            raise ValueError("Stop price is required for stop orders")
        
        if order_type == OrderType.STOP_LIMIT:
            if limit_price is None:
                raise ValueError("Limit price is required for stop-limit orders")
            if stop_price is None:
                raise ValueError("Stop price is required for stop-limit orders")
        
        return values


class OrderUpdate(BaseModel):
    """Schema for updating an order"""
    quantity: Optional[float] = None
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: Optional[TimeInForce] = None
    details: Optional[Dict[str, Any]] = None


class OrderInDB(OrderBase):
    """Schema for order in database"""
    id: str
    trading_account_id: str
    user_id: int
    broker_order_id: Optional[str] = None
    status: OrderStatus
    filled_quantity: Optional[float] = None
    average_fill_price: Optional[float] = None
    details: Optional[Dict[str, Any]] = None
    submitted_at: datetime
    filled_at: Optional[datetime] = None
    canceled_at: Optional[datetime] = None
    expired_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Order(OrderInDB):
    """Schema for order response"""
    pass


# Broker Authentication Schemas
class AlpacaAuth(BaseModel):
    """Alpaca authentication credentials"""
    api_key: str
    api_secret: str
    paper_trading: bool = False


class InteractiveBrokersAuth(BaseModel):
    """Interactive Brokers authentication credentials"""
    username: str
    password: str
    account_id: str
    paper_trading: bool = False


class TDAmeritrade(BaseModel):
    """TD Ameritrade authentication credentials"""
    client_id: str
    refresh_token: str
    account_id: str


class RobinhoodAuth(BaseModel):
    """Robinhood authentication credentials"""
    username: str
    password: str
    mfa_code: Optional[str] = None


class EtradeAuth(BaseModel):
    """E*TRADE authentication credentials"""
    consumer_key: str
    consumer_secret: str
    access_token: Optional[str] = None
    access_token_secret: Optional[str] = None


class TradierAuth(BaseModel):
    """Tradier authentication credentials"""
    api_key: str
    account_id: str
    paper_trading: bool = False


class CustomBrokerAuth(BaseModel):
    """Custom broker authentication credentials"""
    api_url: str
    api_key: str
    api_secret: Optional[str] = None
    additional_params: Optional[Dict[str, Any]] = None


# Combined authentication schema
BrokerAuth = Union[
    AlpacaAuth,
    InteractiveBrokersAuth,
    TDAmeritrade,
    RobinhoodAuth,
    EtradeAuth,
    TradierAuth,
    CustomBrokerAuth
]


# Market Data Schemas
class Quote(BaseModel):
    """Stock quote"""
    symbol: str
    bid_price: float
    ask_price: float
    last_price: float
    volume: int
    timestamp: datetime


class Bar(BaseModel):
    """OHLCV bar"""
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    timestamp: datetime


class OrderBook(BaseModel):
    """Order book"""
    symbol: str
    bids: List[Dict[str, float]]  # List of {price, size}
    asks: List[Dict[str, float]]  # List of {price, size}
    timestamp: datetime
