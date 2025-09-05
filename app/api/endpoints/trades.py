"""
Insider Trades endpoints
"""
from typing import Any, List, Optional
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.db.models import SectorEnum, TransactionTypeEnum
from app.schemas.trading import InsiderTrade, InsiderTradeDetail, InsiderTradeCreate, InsiderTradeUpdate, SectorTradeSummary
from app.schemas.user import User
from app.services.trades import (
    create_trade, get_trade_by_id, get_trades, get_trade_details,
    update_trade, delete_trade, get_sector_summary
)

router = APIRouter()


@router.get("/", response_model=List[InsiderTrade])
async def read_trades(
    skip: int = 0,
    limit: int = 100,
    company_id: Optional[int] = None,
    insider_id: Optional[int] = None,
    filing_id: Optional[int] = None,
    sector: Optional[SectorEnum] = None,
    transaction_type: Optional[TransactionTypeEnum] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve insider trades with optional filters.
    """
    trades = await get_trades(
        db, 
        skip=skip, 
        limit=limit,
        company_id=company_id,
        insider_id=insider_id,
        filing_id=filing_id,
        sector=sector,
        transaction_type=transaction_type,
        min_value=min_value,
        max_value=max_value,
        start_date=start_date,
        end_date=end_date
    )
    return trades


@router.get("/details", response_model=List[InsiderTradeDetail])
async def read_trade_details(
    skip: int = 0,
    limit: int = 100,
    company_id: Optional[int] = None,
    insider_id: Optional[int] = None,
    sector: Optional[SectorEnum] = None,
    transaction_type: Optional[TransactionTypeEnum] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve detailed insider trades with optional filters.
    """
    trades = await get_trade_details(
        db, 
        skip=skip, 
        limit=limit,
        company_id=company_id,
        insider_id=insider_id,
        sector=sector,
        transaction_type=transaction_type,
        min_value=min_value,
        max_value=max_value,
        start_date=start_date,
        end_date=end_date
    )
    return trades


@router.get("/sector-summary", response_model=List[SectorTradeSummary])
async def read_sector_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    transaction_type: Optional[TransactionTypeEnum] = None,
    min_value: Optional[float] = 1000000.0,  # Default $1M
    limit_per_sector: int = 3,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get summary of insider trades by sector.
    """
    summary = await get_sector_summary(
        db,
        start_date=start_date,
        end_date=end_date,
        transaction_type=transaction_type,
        min_value=min_value,
        limit_per_sector=limit_per_sector
    )
    return summary


@router.post("/", response_model=InsiderTrade)
async def create_new_trade(
    trade_in: InsiderTradeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Create new insider trade.
    """
    trade = await create_trade(db, trade_in=trade_in)
    return trade


@router.get("/{trade_id}", response_model=InsiderTradeDetail)
async def read_trade(
    trade_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get a specific insider trade by id with detailed information.
    """
    trade = await get_trade_by_id(db, trade_id=trade_id)
    if not trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Insider trade not found",
        )
    return trade


@router.put("/{trade_id}", response_model=InsiderTrade)
async def update_trade_by_id(
    trade_id: int,
    trade_in: InsiderTradeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Update an insider trade.
    """
    trade = await get_trade_by_id(db, trade_id=trade_id)
    if not trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Insider trade not found",
        )
    trade = await update_trade(db, trade_id=trade_id, trade_in=trade_in)
    return trade


@router.delete("/{trade_id}", response_model=InsiderTrade)
async def delete_trade_by_id(
    trade_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Delete an insider trade.
    """
    trade = await get_trade_by_id(db, trade_id=trade_id)
    if not trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Insider trade not found",
        )
    trade = await delete_trade(db, trade_id=trade_id)
    return trade
