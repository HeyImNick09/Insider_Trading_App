from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.schemas.visualization import (
    TimeSeriesData,
    SectorDistributionData,
    InsiderActivityData,
    CompanyTradeSummary,
    TradingVolumeData,
    VisualizationFilters
)
from app.services.visualization import VisualizationService

router = APIRouter()


@router.post("/time-series", response_model=TimeSeriesData)
async def get_time_series_data(
    filters: VisualizationFilters,
    db: AsyncSession = Depends(deps.get_db),
    current_user = Depends(deps.get_current_user),
):
    """
    Get time series data for insider trades
    """
    try:
        # Parse dates if provided
        start_date = datetime.fromisoformat(filters.start_date) if filters.start_date else None
        end_date = datetime.fromisoformat(filters.end_date) if filters.end_date else None
        
        return await VisualizationService.get_time_series_data(
            db=db,
            start_date=start_date,
            end_date=end_date,
            sector=filters.sector,
            transaction_type=filters.transaction_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating time series data: {str(e)}")


@router.post("/sector-distribution", response_model=SectorDistributionData)
async def get_sector_distribution(
    filters: VisualizationFilters,
    db: AsyncSession = Depends(deps.get_db),
    current_user = Depends(deps.get_current_user),
):
    """
    Get distribution of insider trading by sector
    """
    try:
        # Parse dates if provided
        start_date = datetime.fromisoformat(filters.start_date) if filters.start_date else None
        end_date = datetime.fromisoformat(filters.end_date) if filters.end_date else None
        
        return await VisualizationService.get_sector_distribution(
            db=db,
            start_date=start_date,
            end_date=end_date,
            transaction_type=filters.transaction_type,
            limit=filters.limit or 10
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating sector distribution data: {str(e)}")


@router.post("/insider-activity", response_model=InsiderActivityData)
async def get_insider_activity(
    filters: VisualizationFilters,
    db: AsyncSession = Depends(deps.get_db),
    current_user = Depends(deps.get_current_user),
):
    """
    Get insider activity data for visualization
    """
    try:
        # Parse dates if provided
        start_date = datetime.fromisoformat(filters.start_date) if filters.start_date else None
        end_date = datetime.fromisoformat(filters.end_date) if filters.end_date else None
        
        return await VisualizationService.get_insider_activity(
            db=db,
            company_id=filters.company_id,
            start_date=start_date,
            end_date=end_date,
            limit=filters.limit or 10
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insider activity data: {str(e)}")


@router.post("/company-summary", response_model=List[CompanyTradeSummary])
async def get_company_trade_summary(
    filters: VisualizationFilters,
    db: AsyncSession = Depends(deps.get_db),
    current_user = Depends(deps.get_current_user),
):
    """
    Get summary of insider trading by company
    """
    try:
        # Parse dates if provided
        start_date = datetime.fromisoformat(filters.start_date) if filters.start_date else None
        end_date = datetime.fromisoformat(filters.end_date) if filters.end_date else None
        
        return await VisualizationService.get_company_trade_summary(
            db=db,
            start_date=start_date,
            end_date=end_date,
            sector=filters.sector,
            limit=filters.limit or 10
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating company trade summary: {str(e)}")


@router.post("/trading-volume", response_model=TradingVolumeData)
async def get_trading_volume_data(
    filters: VisualizationFilters,
    db: AsyncSession = Depends(deps.get_db),
    current_user = Depends(deps.get_current_user),
):
    """
    Get trading volume data over time
    """
    try:
        # Parse dates if provided
        start_date = datetime.fromisoformat(filters.start_date) if filters.start_date else None
        end_date = datetime.fromisoformat(filters.end_date) if filters.end_date else None
        
        # Validate interval
        valid_intervals = ['day', 'week', 'month']
        interval = filters.interval if filters.interval in valid_intervals else 'day'
        
        return await VisualizationService.get_trading_volume_data(
            db=db,
            start_date=start_date,
            end_date=end_date,
            interval=interval
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating trading volume data: {str(e)}")
