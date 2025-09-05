from typing import List, Optional
from pydantic import BaseModel


class TimeSeriesData(BaseModel):
    """Time series data for insider trading visualization"""
    dates: List[str]
    purchase_values: List[float]
    sale_values: List[float]


class SectorDistributionData(BaseModel):
    """Sector distribution data for insider trading visualization"""
    sectors: List[str]
    values: List[float]


class InsiderActivityData(BaseModel):
    """Insider activity data for visualization"""
    insider_names: List[str]
    insider_titles: List[str]
    trade_values: List[float]
    trade_counts: List[int]


class CompanyTradeSummary(BaseModel):
    """Summary of insider trading for a company"""
    company_id: int
    company_name: str
    ticker: str
    sector: str
    purchase_value: float
    sale_value: float
    net_value: float
    purchase_count: int
    sale_count: int
    total_trades: int


class TradingVolumeData(BaseModel):
    """Trading volume data over time"""
    dates: List[str]
    counts: List[int]
    values: List[float]


class VisualizationFilters(BaseModel):
    """Filters for visualization data"""
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    sector: Optional[str] = None
    transaction_type: Optional[str] = None
    company_id: Optional[int] = None
    interval: Optional[str] = 'day'
    limit: Optional[int] = 10
