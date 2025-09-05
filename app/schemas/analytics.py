"""
Analytics schemas for the Insider Trading Detection Application
"""
from datetime import datetime, date
from typing import Dict, List, Optional, Any, Union

from pydantic import BaseModel, Field

from app.models.insider_trading import Sector, TransactionCode
from app.schemas.base import BaseSchema
from app.schemas.trading import InsiderTradeDetail


class TimeSeriesPoint(BaseSchema):
    """
    Schema for a single time series data point
    """
    date: date
    value: float


class TimeSeries(BaseSchema):
    """
    Schema for time series data
    """
    name: str
    data: List[TimeSeriesPoint]


class SectorAnalytics(BaseSchema):
    """
    Schema for sector analytics
    """
    sector: SectorEnum
    total_trades: int
    total_value: float
    average_trade_value: float
    largest_trade_value: float
    purchase_count: int
    sale_count: int
    purchase_value: float
    sale_value: float
    net_value: float  # purchase_value - sale_value
    top_trades: List[InsiderTradeDetail]
    time_series: TimeSeries


class CompanyAnalytics(BaseSchema):
    """
    Schema for company analytics
    """
    company_id: int
    company_name: str
    ticker: str
    sector: SectorEnum
    total_trades: int
    total_value: float
    average_trade_value: float
    largest_trade_value: float
    purchase_count: int
    sale_count: int
    purchase_value: float
    sale_value: float
    net_value: float  # purchase_value - sale_value
    top_trades: List[InsiderTradeDetail]
    time_series: TimeSeries


class InsiderAnalytics(BaseSchema):
    """
    Schema for insider analytics
    """
    insider_id: int
    insider_name: str
    title: Optional[str]
    is_director: bool
    is_officer: bool
    is_ten_percent_owner: bool
    total_trades: int
    total_value: float
    average_trade_value: float
    largest_trade_value: float
    purchase_count: int
    sale_count: int
    purchase_value: float
    sale_value: float
    net_value: float  # purchase_value - sale_value
    companies: List[str]  # List of company names
    top_trades: List[InsiderTradeDetail]
    time_series: TimeSeries


class AnalyticsDashboard(BaseSchema):
    """
    Schema for analytics dashboard
    """
    total_trades: int
    total_value: float
    total_companies: int
    total_insiders: int
    recent_trades: List[InsiderTradeDetail]
    sector_breakdown: Dict[SectorEnum, float]  # Sector to total value mapping
    top_companies: List[CompanyAnalytics]
    top_insiders: List[InsiderAnalytics]
    time_series: Dict[str, TimeSeries]  # Different time series data


class AnalyticsRequest(BaseSchema):
    """
    Schema for analytics request with filters
    """
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    sectors: Optional[List[SectorEnum]] = None
    companies: Optional[List[int]] = None  # Company IDs
    insiders: Optional[List[int]] = None  # Insider IDs
    transaction_types: Optional[List[TransactionTypeEnum]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    limit: int = 10


class AnalyticsResponse(BaseSchema):
    """
    Schema for analytics response
    """
    request: AnalyticsRequest
    dashboard: AnalyticsDashboard


class SectorTrade(BaseSchema):
    """
    Schema for a single insider trade in sector-based analytics
    """
    transaction_id: int
    company_name: str
    company_cik: str
    ticker: Optional[str] = None
    insider_name: str
    insider_title: Optional[str] = None
    transaction_date: Optional[str] = None
    transaction_code: Optional[str] = None
    security_title: Optional[str] = None
    shares: float = 0.0
    price_per_share: float = 0.0
    total_value: float = 0.0
    filing_date: str
    filing_url: Optional[str] = None


class TopTradesBySector(BaseSchema):
    """
    Schema for top trades by sector response
    """
    sector: str
    trades: List[SectorTrade]


class SectorTrendPoint(BaseSchema):
    """
    Schema for a single data point in sector trends
    """
    date: str
    transaction_count: int
    total_value: float
    avg_value: float


class SectorTrends(BaseSchema):
    """
    Schema for sector trends over time
    """
    sector: str
    trends: List[SectorTrendPoint]


class SizeBracketData(BaseSchema):
    """
    Schema for data about a specific company size bracket
    """
    transaction_count: int
    total_value: float
    buy_count: int
    sell_count: int
    buy_value: float
    sell_value: float


class TransactionTypeData(BaseSchema):
    """
    Schema for data about a specific transaction type
    """
    count: int
    value: float


class SectorSizeDistribution(BaseSchema):
    """
    Schema for company size distribution within a sector
    """
    total_transactions: int
    total_value: float
    size_distribution: Dict[str, SizeBracketData]
    transaction_types: Dict[str, TransactionTypeData]
