"""
SQLAlchemy models for broker connections and trading accounts
"""
from datetime import datetime
from enum import Enum
from typing import Dict, Any, Optional, List

from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Float, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship

from app.models.encrypted_json import EncryptedJSON

from app.db.base_class import Base


class BrokerType(str, Enum):
    """Supported broker types"""
    ALPACA = "alpaca"
    INTERACTIVE_BROKERS = "interactive_brokers"
    TD_AMERITRADE = "td_ameritrade"
    ROBINHOOD = "robinhood"
    ETRADE = "etrade"
    TRADIER = "tradier"
    CUSTOM = "custom"


class BrokerConnectionStatus(str, Enum):
    """Status of broker connection"""
    PENDING = "pending"
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    EXPIRED = "expired"


class BrokerConnection(Base):
    """Broker connection model"""
    __tablename__ = "broker_connections"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    broker_type = Column(SQLEnum(BrokerType), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(SQLEnum(BrokerConnectionStatus), nullable=False, default=BrokerConnectionStatus.PENDING)
    
    # Credentials and connection details (encrypted in database)
    credentials = Column(EncryptedJSON, nullable=True)
    
    # Connection metadata
    last_connected_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="broker_connections")
    trading_accounts = relationship("TradingAccount", back_populates="broker_connection", cascade="all, delete-orphan")


class AccountType(str, Enum):
    """Trading account types"""
    CASH = "cash"
    MARGIN = "margin"
    IRA = "ira"
    ROTH_IRA = "roth_ira"
    TRADITIONAL_IRA = "traditional_ira"
    CUSTODIAL = "custodial"
    OTHER = "other"


class AccountStatus(str, Enum):
    """Trading account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    RESTRICTED = "restricted"
    CLOSED = "closed"


class TradingAccount(Base):
    """Trading account model"""
    __tablename__ = "trading_accounts"

    id = Column(String, primary_key=True, index=True)
    broker_connection_id = Column(String, ForeignKey("broker_connections.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Account details
    account_number = Column(String, nullable=False, index=True)
    account_name = Column(String, nullable=False)
    account_type = Column(SQLEnum(AccountType), nullable=False, default=AccountType.CASH)
    status = Column(SQLEnum(AccountStatus), nullable=False, default=AccountStatus.ACTIVE)
    
    # Account balances
    cash_balance = Column(Float, nullable=True)
    equity_value = Column(Float, nullable=True)
    total_value = Column(Float, nullable=True)
    buying_power = Column(Float, nullable=True)
    
    # Account metadata
    currency = Column(String, nullable=False, default="USD")
    is_default = Column(Boolean, nullable=False, default=False)
    is_paper_trading = Column(Boolean, nullable=False, default=False)
    
    # Additional account details
    details = Column(JSON, nullable=True)
    
    # Timestamps
    last_synced_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    broker_connection = relationship("BrokerConnection", back_populates="trading_accounts")
    user = relationship("User", back_populates="trading_accounts")
    positions = relationship("Position", back_populates="trading_account", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="trading_account", cascade="all, delete-orphan")


class AssetType(str, Enum):
    """Asset types"""
    STOCK = "stock"
    ETF = "etf"
    OPTION = "option"
    FUTURE = "future"
    FOREX = "forex"
    CRYPTO = "crypto"
    BOND = "bond"
    MUTUAL_FUND = "mutual_fund"
    OTHER = "other"


class Position(Base):
    """Trading position model"""
    __tablename__ = "positions"

    id = Column(String, primary_key=True, index=True)
    trading_account_id = Column(String, ForeignKey("trading_accounts.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Position details
    symbol = Column(String, nullable=False, index=True)
    asset_type = Column(SQLEnum(AssetType), nullable=False)
    quantity = Column(Float, nullable=False)
    
    # Position values
    average_entry_price = Column(Float, nullable=True)
    current_price = Column(Float, nullable=True)
    market_value = Column(Float, nullable=True)
    cost_basis = Column(Float, nullable=True)
    unrealized_pl = Column(Float, nullable=True)
    unrealized_pl_percent = Column(Float, nullable=True)
    
    # Additional position details
    details = Column(JSON, nullable=True)
    
    # Timestamps
    last_updated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    trading_account = relationship("TradingAccount", back_populates="positions")
    user = relationship("User", back_populates="positions")


class OrderSide(str, Enum):
    """Order sides"""
    BUY = "buy"
    SELL = "sell"


class OrderType(str, Enum):
    """Order types"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"


class OrderStatus(str, Enum):
    """Order statuses"""
    PENDING = "pending"
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELED = "canceled"
    REJECTED = "rejected"
    EXPIRED = "expired"


class TimeInForce(str, Enum):
    """Time in force options"""
    DAY = "day"
    GTC = "gtc"  # Good Till Canceled
    IOC = "ioc"  # Immediate or Cancel
    FOK = "fok"  # Fill or Kill
    GTD = "gtd"  # Good Till Date


class Order(Base):
    """Trading order model"""
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True)
    trading_account_id = Column(String, ForeignKey("trading_accounts.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Order details
    broker_order_id = Column(String, nullable=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    asset_type = Column(SQLEnum(AssetType), nullable=False)
    side = Column(SQLEnum(OrderSide), nullable=False)
    type = Column(SQLEnum(OrderType), nullable=False)
    quantity = Column(Float, nullable=False)
    
    # Price details
    limit_price = Column(Float, nullable=True)
    stop_price = Column(Float, nullable=True)
    average_fill_price = Column(Float, nullable=True)
    
    # Order status
    status = Column(SQLEnum(OrderStatus), nullable=False)
    filled_quantity = Column(Float, nullable=True, default=0)
    time_in_force = Column(SQLEnum(TimeInForce), nullable=False, default=TimeInForce.DAY)
    
    # Additional order details
    details = Column(JSON, nullable=True)
    
    # Timestamps
    submitted_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    filled_at = Column(DateTime, nullable=True)
    canceled_at = Column(DateTime, nullable=True)
    expired_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    trading_account = relationship("TradingAccount", back_populates="orders")
    user = relationship("User", back_populates="orders")
