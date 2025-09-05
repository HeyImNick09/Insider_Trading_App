"""
Database models for the Insider Trading Detection Application
"""
import enum
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey, 
    Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.db.session import Base


class SectorEnum(str, enum.Enum):
    """
    Enumeration of target sectors
    """
    TECHNOLOGY = "Technology"
    HEALTHCARE = "Healthcare"
    REAL_ESTATE = "Real Estate"
    OTHER = "Other"


class TransactionTypeEnum(str, enum.Enum):
    """
    Enumeration of transaction types from Form 4
    """
    PURCHASE = "P"  # Purchase
    SALE = "S"      # Sale
    GRANT = "A"     # Grant/Award
    OTHER = "O"     # Other


class User(Base):
    """
    User model for authentication and authorization
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, index=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    alert_settings = relationship("AlertSetting", back_populates="user")


class Company(Base):
    """
    Company model for storing company information
    """
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    cik = Column(String, unique=True, index=True, nullable=False)
    ticker = Column(String, index=True)
    name = Column(String, index=True, nullable=False)
    sector = Column(Enum(SectorEnum), index=True)
    industry = Column(String, index=True)
    description = Column(Text)
    website = Column(String)
    metadata = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    filings = relationship("Filing", back_populates="company")
    trades = relationship("InsiderTrade", back_populates="company")


class Filing(Base):
    """
    SEC Filing model for storing Form 4 filing information
    """
    __tablename__ = "filings"

    id = Column(Integer, primary_key=True, index=True)
    accession_number = Column(String, unique=True, index=True, nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    filing_date = Column(DateTime, index=True, nullable=False)
    form_type = Column(String, index=True, nullable=False)
    url = Column(String, nullable=False)
    is_processed = Column(Boolean, default=False, index=True)
    processing_errors = Column(Text)
    raw_content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    company = relationship("Company", back_populates="filings")
    trades = relationship("InsiderTrade", back_populates="filing")


class Insider(Base):
    """
    Insider model for storing information about company insiders
    """
    __tablename__ = "insiders"

    id = Column(Integer, primary_key=True, index=True)
    cik = Column(String, index=True)
    name = Column(String, index=True, nullable=False)
    title = Column(String)
    is_director = Column(Boolean, default=False)
    is_officer = Column(Boolean, default=False)
    is_ten_percent_owner = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    trades = relationship("InsiderTrade", back_populates="insider")


class InsiderTrade(Base):
    """
    Insider Trade model for storing individual transactions from Form 4
    """
    __tablename__ = "insider_trades"

    id = Column(Integer, primary_key=True, index=True)
    filing_id = Column(Integer, ForeignKey("filings.id"), nullable=False)
    insider_id = Column(Integer, ForeignKey("insiders.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    transaction_date = Column(DateTime, index=True, nullable=False)
    transaction_type = Column(Enum(TransactionTypeEnum), index=True, nullable=False)
    shares_traded = Column(Float, nullable=False)
    price_per_share = Column(Float)
    total_value = Column(Float, index=True)
    shares_owned_after = Column(Float)
    direct_or_indirect = Column(String(1))  # D for Direct, I for Indirect
    security_type = Column(String)  # Common Stock, Option, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    filing = relationship("Filing", back_populates="trades")
    insider = relationship("Insider", back_populates="trades")
    company = relationship("Company", back_populates="trades")


class AlertSetting(Base):
    """
    Alert Settings model for user notification preferences
    """
    __tablename__ = "alert_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    min_trade_value = Column(Float, default=1000000.0)  # Default $1M
    sectors = Column(JSONB)  # Array of sectors to monitor
    email_alerts = Column(Boolean, default=True)
    browser_alerts = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="alert_settings")


class Notification(Base):
    """
    Notification model for storing user notifications
    """
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    trade_id = Column(Integer, ForeignKey("insider_trades.id"))
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    trade = relationship("InsiderTrade")


class AnalyticsCache(Base):
    """
    Analytics Cache model for storing pre-computed analytics
    """
    __tablename__ = "analytics_cache"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String, unique=True, index=True, nullable=False)
    data = Column(JSONB, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
