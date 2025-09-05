"""
Data models for insider trading information from SEC Form 4 filings.
"""
from datetime import datetime
from enum import Enum
from typing import List, Optional

from sqlalchemy import (
    Boolean, Column, DateTime, Enum as SQLAEnum, Float, ForeignKey, Integer, String, Text
)
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class TransactionCode(str, Enum):
    """
    SEC Form 4 transaction codes.
    
    P: Purchase
    S: Sale
    A: Grant/Award
    D: Sale back to issuer
    F: Payment of exercise price or tax liability
    I: Discretionary transaction
    M: Exercise or conversion of derivative security
    C: Conversion of derivative security
    E: Expiration of short derivative position
    H: Expiration of long derivative position
    O: Exercise of out-of-money derivative security
    X: Exercise of in-the-money derivative security
    G: Gift
    L: Small acquisition
    W: Acquisition or disposition by will or laws of descent
    Z: Deposit into or withdrawal from voting trust
    J: Other acquisition or disposition
    K: Transaction in equity swap
    U: Disposition due to tender of shares in change of control transaction
    V: Transaction voluntarily reported earlier than required
    """
    PURCHASE = "P"
    SALE = "S"
    GRANT = "A"
    SALE_TO_ISSUER = "D"
    PAYMENT = "F"
    DISCRETIONARY = "I"
    EXERCISE = "M"
    CONVERSION = "C"
    EXPIRATION_SHORT = "E"
    EXPIRATION_LONG = "H"
    EXERCISE_OUT_OF_MONEY = "O"
    EXERCISE_IN_THE_MONEY = "X"
    GIFT = "G"
    SMALL_ACQUISITION = "L"
    WILL = "W"
    VOTING_TRUST = "Z"
    OTHER = "J"
    EQUITY_SWAP = "K"
    TENDER = "U"
    VOLUNTARY = "V"


class Sector(str, Enum):
    """
    Industry sectors for categorizing companies.
    """
    TECHNOLOGY = "Technology"
    MEDICINE = "Medicine"
    REAL_ESTATE = "Real Estate"
    OTHER = "Other"


class Company(Base):
    """
    Model representing a company in the database.
    """
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True, nullable=False)
    cik = Column(String(10), unique=True, index=True, nullable=False)
    ticker = Column(String(10), index=True)
    sector = Column(SQLAEnum(Sector), index=True, default=Sector.OTHER)
    description = Column(Text)
    website = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    insiders = relationship("Insider", back_populates="company")
    filings = relationship("Filing", back_populates="company")

    def __repr__(self):
        return f"<Company(name='{self.name}', cik='{self.cik}', sector='{self.sector}')>"


class Insider(Base):
    """
    Model representing an insider (reporting person) in the database.
    """
    __tablename__ = "insiders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True, nullable=False)
    cik = Column(String(10), index=True)
    title = Column(String(255))
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    is_director = Column(Boolean, default=False)
    is_officer = Column(Boolean, default=False)
    is_ten_percent_owner = Column(Boolean, default=False)
    is_other = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="insiders")
    filings = relationship("Filing", back_populates="insider")

    def __repr__(self):
        return f"<Insider(name='{self.name}', title='{self.title}', company_id={self.company_id})>"


class Filing(Base):
    """
    Model representing a Form 4 filing in the database.
    """
    __tablename__ = "filings"

    id = Column(Integer, primary_key=True, index=True)
    accession_number = Column(String(20), unique=True, index=True, nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    insider_id = Column(Integer, ForeignKey("insiders.id"), nullable=False)
    filing_date = Column(DateTime, index=True, nullable=False)
    document_url = Column(String(255))
    source_type = Column(String(10), default="xml")  # xml or text
    processed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="filings")
    insider = relationship("Insider", back_populates="filings")
    transactions = relationship("Transaction", back_populates="filing", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Filing(accession_number='{self.accession_number}', filing_date='{self.filing_date}')>"


class Transaction(Base):
    """
    Model representing a transaction reported in a Form 4 filing.
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    filing_id = Column(Integer, ForeignKey("filings.id"), nullable=False)
    security_title = Column(String(255))
    transaction_date = Column(DateTime, index=True)
    transaction_code = Column(SQLAEnum(TransactionCode), index=True)
    shares = Column(Float)
    price_per_share = Column(Float)
    total_value = Column(Float, index=True)
    direct_or_indirect = Column(String(1))  # D for Direct, I for Indirect
    shares_owned_following_transaction = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    filing = relationship("Filing", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction(security='{self.security_title}', code='{self.transaction_code}', shares={self.shares}, value=${self.total_value})>"


class Alert(Base):
    """
    Model for user alerts on significant insider trading activity.
    """
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)  # Will be a foreign key when user model is created
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    alert_type = Column(String(50), index=True)  # e.g., "large_purchase", "large_sale", "ceo_activity"
    threshold_value = Column(Float)  # The threshold that triggered this alert
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    transaction = relationship("Transaction")

    def __repr__(self):
        return f"<Alert(type='{self.alert_type}', transaction_id={self.transaction_id}, is_read={self.is_read})>"


class UserPreference(Base):
    """
    Model for user preferences related to insider trading alerts and dashboard.
    """
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True)  # Will be a foreign key when user model is created
    alert_min_transaction_value = Column(Float, default=100000.0)
    alert_sectors = Column(String(255), default="Technology,Medicine,Real Estate")
    alert_transaction_codes = Column(String(255), default="P,S")
    email_alerts_enabled = Column(Boolean, default=True)
    browser_alerts_enabled = Column(Boolean, default=True)
    dashboard_default_view = Column(String(50), default="recent")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<UserPreference(user_id={self.user_id}, min_value=${self.alert_min_transaction_value})>"
