"""
Analytics endpoints
"""
from typing import Any, Dict, List, Optional
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.db.models import SectorEnum, TransactionTypeEnum
from app.schemas.analytics import (
    AnalyticsRequest, AnalyticsResponse, AnalyticsDashboard,
    SectorAnalytics, CompanyAnalytics, InsiderAnalytics,
    SectorTrade, TopTradesBySector, SectorTrendPoint, SectorTrends,
    SizeBracketData, TransactionTypeData, SectorSizeDistribution
)
from app.schemas.user import User
from app.services.analytics import (
    get_analytics_dashboard, get_sector_analytics,
    get_company_analytics, get_insider_analytics,
    get_top_trades_by_sector, analyze_sector_trends,
    analyze_company_size_distribution
)

router = APIRouter()


@router.post("/dashboard", response_model=AnalyticsResponse)
async def get_dashboard(
    request: AnalyticsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics dashboard with customizable filters.
    """
    dashboard = await get_analytics_dashboard(db, request)
    return AnalyticsResponse(request=request, dashboard=dashboard)


@router.get("/sectors", response_model=List[SectorAnalytics])
async def get_sectors_analytics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: List[SectorEnum] = Query(None),
    transaction_types: List[TransactionTypeEnum] = Query(None),
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics for sectors with optional filters.
    """
    analytics = await get_sector_analytics(
        db,
        start_date=start_date,
        end_date=end_date,
        sectors=sectors,
        transaction_types=transaction_types,
        min_value=min_value,
        max_value=max_value
    )
    return analytics


@router.get("/companies", response_model=List[CompanyAnalytics])
async def get_companies_analytics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: List[SectorEnum] = Query(None),
    companies: List[int] = Query(None),
    transaction_types: List[TransactionTypeEnum] = Query(None),
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics for companies with optional filters.
    """
    analytics = await get_company_analytics(
        db,
        start_date=start_date,
        end_date=end_date,
        sectors=sectors,
        companies=companies,
        transaction_types=transaction_types,
        min_value=min_value,
        max_value=max_value,
        limit=limit
    )
    return analytics


@router.get("/companies/{company_id}", response_model=CompanyAnalytics)
async def get_company_analytics_by_id(
    company_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    transaction_types: List[TransactionTypeEnum] = Query(None),
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics for a specific company.
    """
    analytics = await get_company_analytics(
        db,
        start_date=start_date,
        end_date=end_date,
        companies=[company_id],
        transaction_types=transaction_types,
        min_value=min_value,
        max_value=max_value,
        limit=1
    )
    if not analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found or no data available",
        )
    return analytics[0]


@router.get("/insiders", response_model=List[InsiderAnalytics])
async def get_insiders_analytics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: List[SectorEnum] = Query(None),
    companies: List[int] = Query(None),
    insiders: List[int] = Query(None),
    transaction_types: List[TransactionTypeEnum] = Query(None),
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics for insiders with optional filters.
    """
    analytics = await get_insider_analytics(
        db,
        start_date=start_date,
        end_date=end_date,
        sectors=sectors,
        companies=companies,
        insiders=insiders,
        transaction_types=transaction_types,
        min_value=min_value,
        max_value=max_value,
        limit=limit
    )
    return analytics


@router.get("/insiders/{insider_id}", response_model=InsiderAnalytics)
async def get_insider_analytics_by_id(
    insider_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    companies: List[int] = Query(None),
    transaction_types: List[TransactionTypeEnum] = Query(None),
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get analytics for a specific insider.
    """
    analytics = await get_insider_analytics(
        db,
        start_date=start_date,
        end_date=end_date,
        companies=companies,
        insiders=[insider_id],
        transaction_types=transaction_types,
        min_value=min_value,
        max_value=max_value,
        limit=1
    )
    if not analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Insider not found or no data available",
        )
    return analytics[0]


@router.get("/top-trades-by-sector", response_model=Dict[str, List[SectorTrade]])
async def get_top_trades_by_sector_endpoint(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit_per_sector: int = Query(3, ge=1, le=10),
    min_value: Optional[float] = Query(None, ge=0),
    sectors: List[str] = Query(["Technology", "Medicine", "Real Estate"]),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get top trades by sector based on transaction value.
    
    Returns the largest capital trades for each specified sector.
    By default, returns the top 3 trades for Technology, Medicine, and Real Estate sectors.
    """
    top_trades = await get_top_trades_by_sector(
        db,
        start_date=start_date,
        end_date=end_date,
        limit_per_sector=limit_per_sector,
        min_value=min_value,
        include_sectors=sectors
    )
    return top_trades


@router.get("/sector-trends", response_model=Dict[str, List[SectorTrendPoint]])
async def get_sector_trends_endpoint(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: List[str] = Query(["Technology", "Medicine", "Real Estate"]),
    interval: str = Query("month", regex="^(day|week|month|quarter|year)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get sector trends over time.
    
    Returns time series data for each specified sector showing transaction counts and values over time.
    Data is grouped by the specified interval (day, week, month, quarter, or year).
    By default, analyzes Technology, Medicine, and Real Estate sectors with monthly intervals.
    """
    trends = await analyze_sector_trends(
        db,
        start_date=start_date,
        end_date=end_date,
        sectors=sectors,
        interval=interval
    )
    return trends


@router.get("/company-size-distribution", response_model=Dict[str, SectorSizeDistribution])
async def get_company_size_distribution_endpoint(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: List[str] = Query(["Technology", "Medicine", "Real Estate"]),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get insider trading patterns by company size within sectors.
    
    Returns distribution of insider trading activity across different company size brackets
    (small cap, mid cap, large cap, etc.) for each specified sector.
    Includes transaction counts, values, and buy/sell ratios for each size bracket.
    """
    distribution = await analyze_company_size_distribution(
        db,
        start_date=start_date,
        end_date=end_date,
        sectors=sectors
    )
    return distribution
