"""
Schemas for insider trading data
"""
from datetime import datetime
from typing import Dict, List, Optional, Any

from pydantic import BaseModel, Field

from app.db.models import SectorEnum, TransactionTypeEnum
from app.schemas.base import BaseSchema


class CompanyBase(BaseSchema):
    """
    Base schema for company data
    """
    cik: str
    ticker: Optional[str] = None
    name: str
    sector: Optional[SectorEnum] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None


class CompanyCreate(CompanyBase):
    """
    Schema for creating a new company
    """
    metadata: Optional[Dict[str, Any]] = None


class CompanyUpdate(BaseSchema):
    """
    Schema for updating an existing company
    """
    ticker: Optional[str] = None
    name: Optional[str] = None
    sector: Optional[SectorEnum] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class Company(CompanyBase):
    """
    Schema for company response
    """
    id: int
    created_at: datetime
    updated_at: datetime


class InsiderBase(BaseSchema):
    """
    Base schema for insider data
    """
    cik: Optional[str] = None
    name: str
    title: Optional[str] = None
    is_director: bool = False
    is_officer: bool = False
    is_ten_percent_owner: bool = False


class InsiderCreate(InsiderBase):
    """
    Schema for creating a new insider
    """
    pass


class InsiderUpdate(BaseSchema):
    """
    Schema for updating an existing insider
    """
    name: Optional[str] = None
    title: Optional[str] = None
    is_director: Optional[bool] = None
    is_officer: Optional[bool] = None
    is_ten_percent_owner: Optional[bool] = None


class Insider(InsiderBase):
    """
    Schema for insider response
    """
    id: int
    created_at: datetime
    updated_at: datetime


class FilingBase(BaseSchema):
    """
    Base schema for SEC filing data
    """
    accession_number: str
    company_id: int
    filing_date: datetime
    form_type: str
    url: str


class FilingCreate(FilingBase):
    """
    Schema for creating a new filing
    """
    raw_content: Optional[str] = None


class FilingUpdate(BaseSchema):
    """
    Schema for updating an existing filing
    """
    is_processed: Optional[bool] = None
    processing_errors: Optional[str] = None
    raw_content: Optional[str] = None


class Filing(FilingBase):
    """
    Schema for filing response
    """
    id: int
    is_processed: bool
    processing_errors: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class InsiderTradeBase(BaseSchema):
    """
    Base schema for insider trade data
    """
    filing_id: int
    insider_id: int
    company_id: int
    transaction_date: datetime
    transaction_type: TransactionTypeEnum
    shares_traded: float
    price_per_share: Optional[float] = None
    total_value: Optional[float] = None
    shares_owned_after: Optional[float] = None
    direct_or_indirect: Optional[str] = None
    security_type: Optional[str] = None


class InsiderTradeCreate(InsiderTradeBase):
    """
    Schema for creating a new insider trade
    """
    pass


class InsiderTradeUpdate(BaseSchema):
    """
    Schema for updating an existing insider trade
    """
    shares_traded: Optional[float] = None
    price_per_share: Optional[float] = None
    total_value: Optional[float] = None
    shares_owned_after: Optional[float] = None


class InsiderTrade(InsiderTradeBase):
    """
    Schema for insider trade response
    """
    id: int
    created_at: datetime
    updated_at: datetime


class InsiderTradeDetail(InsiderTrade):
    """
    Schema for detailed insider trade response with related data
    """
    company: Company
    insider: Insider
    filing: Filing


class SectorTradeSummary(BaseSchema):
    """
    Schema for sector trade summary
    """
    sector: SectorEnum
    total_trades: int
    total_value: float
    largest_trades: List[InsiderTradeDetail]


class AlertSettingBase(BaseSchema):
    """
    Base schema for alert settings
    """
    user_id: int
    min_trade_value: float = 1000000.0  # Default $1M
    sectors: List[SectorEnum]
    email_alerts: bool = True
    browser_alerts: bool = True


class AlertSettingCreate(AlertSettingBase):
    """
    Schema for creating new alert settings
    """
    pass


class AlertSettingUpdate(BaseSchema):
    """
    Schema for updating existing alert settings
    """
    min_trade_value: Optional[float] = None
    sectors: Optional[List[SectorEnum]] = None
    email_alerts: Optional[bool] = None
    browser_alerts: Optional[bool] = None


class AlertSetting(AlertSettingBase):
    """
    Schema for alert setting response
    """
    id: int
    created_at: datetime
    updated_at: datetime


class NotificationBase(BaseSchema):
    """
    Base schema for notification
    """
    user_id: int
    trade_id: Optional[int] = None
    title: str
    message: str


class NotificationCreate(NotificationBase):
    """
    Schema for creating a new notification
    """
    pass


class Notification(NotificationBase):
    """
    Schema for notification response
    """
    id: int
    is_read: bool = False
    created_at: datetime
    trade: Optional[InsiderTrade] = None
