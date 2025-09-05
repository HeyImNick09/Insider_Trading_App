"""
Stock price model for storing historical price data
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class StockPrice(Base):
    """
    Model for storing historical stock price data
    """
    __tablename__ = "stock_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True, nullable=False)
    date = Column(Date, nullable=False)
    open_price = Column(Float, nullable=False)
    high_price = Column(Float, nullable=False)
    low_price = Column(Float, nullable=False)
    close_price = Column(Float, nullable=False)
    adjusted_close = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    
    # Ensure we don't have duplicate entries for the same ticker and date
    __table_args__ = (
        UniqueConstraint('ticker', 'date', name='uix_ticker_date'),
    )
    
    # Relationships
    company = relationship(
        "Company",
        primaryjoin="foreign(StockPrice.ticker) == Company.ticker",
        viewonly=True
    )
