"""
Database models for trade and performance tracking.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, 
    ForeignKey, Text, JSON, Enum, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

class Signal(Base):
    """Signal model for storing trading signals."""
    __tablename__ = 'signals'
    
    id = Column(String(36), primary_key=True)
    symbol = Column(String(10), nullable=False, index=True)
    company_name = Column(String(100), nullable=True)
    signal_type = Column(String(50), nullable=False, index=True)
    direction = Column(String(10), nullable=False)  # 'buy' or 'sell'
    confidence = Column(Float, nullable=False)
    generated_at = Column(DateTime, nullable=False, default=datetime.now)
    expiration_at = Column(DateTime, nullable=True)
    source = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    current_price = Column(Float, nullable=True)
    target_price = Column(Float, nullable=True)
    stop_price = Column(Float, nullable=True)
    sector = Column(String(50), nullable=True, index=True)
    industry = Column(String(50), nullable=True)
    market_cap = Column(Float, nullable=True)
    volume = Column(Integer, nullable=True)
    metadata = Column(JSON, nullable=True)
    
    # Relationships
    trades = relationship("Trade", back_populates="signal")
    
    def __repr__(self):
        return f"<Signal(id='{self.id}', symbol='{self.symbol}', type='{self.signal_type}')>"


class Trade(Base):
    """Trade model for storing executed trades."""
    __tablename__ = 'trades'
    
    id = Column(String(36), primary_key=True)
    signal_id = Column(String(36), ForeignKey('signals.id'), nullable=True, index=True)
    alpaca_order_id = Column(String(36), nullable=True)
    symbol = Column(String(10), nullable=False, index=True)
    side = Column(String(10), nullable=False)  # 'buy' or 'sell'
    quantity = Column(Integer, nullable=False)
    entry_price = Column(Float, nullable=False)
    entry_time = Column(DateTime, nullable=False, default=datetime.now)
    exit_price = Column(Float, nullable=True)
    exit_time = Column(DateTime, nullable=True)
    stop_loss_price = Column(Float, nullable=True)
    take_profit_price = Column(Float, nullable=True)
    status = Column(String(20), nullable=False, default='open', index=True)  # 'open', 'closed', 'canceled'
    profit_loss = Column(Float, nullable=True)
    profit_loss_percent = Column(Float, nullable=True)
    commission = Column(Float, nullable=True, default=0.0)
    notes = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True)
    
    # Relationships
    signal = relationship("Signal", back_populates="trades")
    
    def __repr__(self):
        return f"<Trade(id='{self.id}', symbol='{self.symbol}', side='{self.side}', status='{self.status}')>"


class PortfolioSnapshot(Base):
    """Portfolio snapshot model for tracking portfolio value over time."""
    __tablename__ = 'portfolio_snapshots'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.now, index=True)
    portfolio_value = Column(Float, nullable=False)
    cash = Column(Float, nullable=False)
    equity = Column(Float, nullable=False)
    long_market_value = Column(Float, nullable=True)
    short_market_value = Column(Float, nullable=True)
    buying_power = Column(Float, nullable=True)
    initial_margin = Column(Float, nullable=True)
    maintenance_margin = Column(Float, nullable=True)
    day_trade_buying_power = Column(Float, nullable=True)
    
    def __repr__(self):
        return f"<PortfolioSnapshot(id={self.id}, timestamp='{self.timestamp}', value=${self.portfolio_value})>"


class PositionSnapshot(Base):
    """Position snapshot model for tracking positions over time."""
    __tablename__ = 'position_snapshots'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    portfolio_snapshot_id = Column(Integer, ForeignKey('portfolio_snapshots.id'), nullable=False, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    avg_entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    market_value = Column(Float, nullable=False)
    cost_basis = Column(Float, nullable=False)
    unrealized_pl = Column(Float, nullable=False)
    unrealized_plpc = Column(Float, nullable=False)
    
    # Relationships
    portfolio_snapshot = relationship("PortfolioSnapshot")
    
    def __repr__(self):
        return f"<PositionSnapshot(id={self.id}, symbol='{self.symbol}', qty={self.quantity})>"


class SignalPerformance(Base):
    """Signal performance model for tracking signal performance metrics."""
    __tablename__ = 'signal_performance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    signal_type = Column(String(50), nullable=False, index=True)
    period = Column(String(10), nullable=False, index=True)  # 'day', 'week', 'month', 'year', 'all'
    timestamp = Column(DateTime, nullable=False, default=datetime.now)
    count = Column(Integer, nullable=False, default=0)
    win_count = Column(Integer, nullable=False, default=0)
    loss_count = Column(Integer, nullable=False, default=0)
    win_rate = Column(Float, nullable=False, default=0.0)
    avg_return = Column(Float, nullable=False, default=0.0)
    max_return = Column(Float, nullable=False, default=0.0)
    min_return = Column(Float, nullable=False, default=0.0)
    total_profit = Column(Float, nullable=False, default=0.0)
    total_loss = Column(Float, nullable=False, default=0.0)
    profit_factor = Column(Float, nullable=False, default=0.0)
    sharpe_ratio = Column(Float, nullable=True)
    
    def __repr__(self):
        return f"<SignalPerformance(id={self.id}, type='{self.signal_type}', period='{self.period}', win_rate={self.win_rate})>"


class SectorPerformance(Base):
    """Sector performance model for tracking sector performance metrics."""
    __tablename__ = 'sector_performance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sector = Column(String(50), nullable=False, index=True)
    period = Column(String(10), nullable=False, index=True)  # 'day', 'week', 'month', 'year', 'all'
    timestamp = Column(DateTime, nullable=False, default=datetime.now)
    count = Column(Integer, nullable=False, default=0)
    win_count = Column(Integer, nullable=False, default=0)
    loss_count = Column(Integer, nullable=False, default=0)
    win_rate = Column(Float, nullable=False, default=0.0)
    avg_return = Column(Float, nullable=False, default=0.0)
    total_profit = Column(Float, nullable=False, default=0.0)
    total_loss = Column(Float, nullable=False, default=0.0)
    weight = Column(Float, nullable=False, default=0.0)
    
    def __repr__(self):
        return f"<SectorPerformance(id={self.id}, sector='{self.sector}', period='{self.period}', win_rate={self.win_rate})>"


class TradingDay(Base):
    """Trading day model for tracking daily performance metrics."""
    __tablename__ = 'trading_days'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, unique=True, index=True)
    open_value = Column(Float, nullable=False)
    close_value = Column(Float, nullable=False)
    high_value = Column(Float, nullable=True)
    low_value = Column(Float, nullable=True)
    daily_return = Column(Float, nullable=False)
    daily_return_percent = Column(Float, nullable=False)
    trade_count = Column(Integer, nullable=False, default=0)
    win_count = Column(Integer, nullable=False, default=0)
    loss_count = Column(Integer, nullable=False, default=0)
    win_rate = Column(Float, nullable=False, default=0.0)
    profit_loss = Column(Float, nullable=False, default=0.0)
    
    def __repr__(self):
        return f"<TradingDay(id={self.id}, date='{self.date}', return={self.daily_return_percent}%)>"


class CircuitBreakerEvent(Base):
    """Circuit breaker event model for tracking when circuit breakers are triggered."""
    __tablename__ = 'circuit_breaker_events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.now)
    reason = Column(String(100), nullable=False)
    portfolio_value = Column(Float, nullable=False)
    daily_loss = Column(Float, nullable=True)
    daily_loss_percent = Column(Float, nullable=True)
    drawdown = Column(Float, nullable=True)
    drawdown_percent = Column(Float, nullable=True)
    reset_timestamp = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<CircuitBreakerEvent(id={self.id}, timestamp='{self.timestamp}', reason='{self.reason}')>"


class Settings(Base):
    """Settings model for storing configuration settings."""
    __tablename__ = 'settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(50), nullable=False, unique=True)
    value = Column(Text, nullable=True)
    value_type = Column(String(20), nullable=False)  # 'string', 'integer', 'float', 'boolean', 'json'
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f"<Settings(key='{self.key}', value='{self.value}')>"


def get_engine(db_url="sqlite:///alpaca_trading.db"):
    """Create database engine."""
    return create_engine(db_url)


def get_session(engine):
    """Create database session."""
    Session = sessionmaker(bind=engine)
    return Session()


def init_db(engine):
    """Initialize database by creating all tables."""
    Base.metadata.create_all(engine)


def drop_db(engine):
    """Drop all tables from database."""
    Base.metadata.drop_all(engine)
