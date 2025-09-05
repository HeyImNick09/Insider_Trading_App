"""
Trades service for handling insider trades
"""
from typing import List, Optional, Dict, Any
from datetime import date, datetime

from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import InsiderTrade, Filing, Company, Insider, SectorEnum, TransactionTypeEnum
from app.schemas.trading import InsiderTradeCreate, InsiderTradeUpdate, SectorTradeSummary
from app.services.notifications import process_trade_notifications


async def get_trade_by_id(db: AsyncSession, trade_id: int) -> Optional[InsiderTrade]:
    """
    Get a trade by ID with related entities
    """
    query = (
        select(InsiderTrade)
        .options(
            joinedload(InsiderTrade.company),
            joinedload(InsiderTrade.insider),
            joinedload(InsiderTrade.filing)
        )
        .where(InsiderTrade.id == trade_id)
    )
    result = await db.execute(query)
    return result.scalars().first()


async def get_trades(
    db: AsyncSession, 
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
    end_date: Optional[date] = None
) -> List[InsiderTrade]:
    """
    Get multiple trades with filters and pagination
    """
    query = select(InsiderTrade)
    
    # Apply filters
    filters = []
    if company_id:
        filters.append(InsiderTrade.company_id == company_id)
    if insider_id:
        filters.append(InsiderTrade.insider_id == insider_id)
    if filing_id:
        filters.append(InsiderTrade.filing_id == filing_id)
    if sector:
        # This requires a join with Company
        query = query.join(Company)
        filters.append(Company.sector == sector)
    if transaction_type:
        filters.append(InsiderTrade.transaction_type == transaction_type)
    if min_value:
        filters.append(InsiderTrade.total_value >= min_value)
    if max_value:
        filters.append(InsiderTrade.total_value <= max_value)
    if start_date:
        filters.append(InsiderTrade.transaction_date >= start_date)
    if end_date:
        filters.append(InsiderTrade.transaction_date <= end_date)
    
    if filters:
        query = query.where(and_(*filters))
    
    # Apply sorting and pagination
    query = query.order_by(desc(InsiderTrade.transaction_date)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def get_trade_details(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100,
    company_id: Optional[int] = None,
    insider_id: Optional[int] = None,
    sector: Optional[SectorEnum] = None,
    transaction_type: Optional[TransactionTypeEnum] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> List[InsiderTrade]:
    """
    Get multiple trades with details and filters
    """
    query = (
        select(InsiderTrade)
        .options(
            joinedload(InsiderTrade.company),
            joinedload(InsiderTrade.insider),
            joinedload(InsiderTrade.filing)
        )
    )
    
    # Apply filters
    filters = []
    if company_id:
        filters.append(InsiderTrade.company_id == company_id)
    if insider_id:
        filters.append(InsiderTrade.insider_id == insider_id)
    if sector:
        # This requires a join with Company
        query = query.join(Company, InsiderTrade.company_id == Company.id)
        filters.append(Company.sector == sector)
    if transaction_type:
        filters.append(InsiderTrade.transaction_type == transaction_type)
    if min_value:
        filters.append(InsiderTrade.total_value >= min_value)
    if max_value:
        filters.append(InsiderTrade.total_value <= max_value)
    if start_date:
        filters.append(InsiderTrade.transaction_date >= start_date)
    if end_date:
        filters.append(InsiderTrade.transaction_date <= end_date)
    
    if filters:
        query = query.where(and_(*filters))
    
    # Apply sorting and pagination
    query = query.order_by(desc(InsiderTrade.total_value)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def create_trade(db: AsyncSession, trade_in: InsiderTradeCreate) -> InsiderTrade:
    """
    Create a new insider trade
    """
    db_trade = InsiderTrade(
        filing_id=trade_in.filing_id,
        insider_id=trade_in.insider_id,
        company_id=trade_in.company_id,
        transaction_date=trade_in.transaction_date,
        transaction_type=trade_in.transaction_type,
        shares_traded=trade_in.shares_traded,
        price_per_share=trade_in.price_per_share,
        total_value=trade_in.total_value,
        shares_owned_after=trade_in.shares_owned_after,
        direct_or_indirect=trade_in.direct_or_indirect,
        security_type=trade_in.security_type
    )
    db.add(db_trade)
    await db.commit()
    await db.refresh(db_trade)
    return db_trade


async def update_trade(
    db: AsyncSession, trade_id: int, trade_in: InsiderTradeUpdate
) -> Optional[InsiderTrade]:
    """
    Update an insider trade
    """
    trade = await get_trade_by_id(db, trade_id)
    if not trade:
        return None
    
    update_data = trade_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(trade, field, value)
    
    await db.commit()
    await db.refresh(trade)
    return trade


async def delete_trade(db: AsyncSession, trade_id: int) -> Optional[InsiderTrade]:
    """
    Delete an insider trade
    """
    trade = await get_trade_by_id(db, trade_id)
    if not trade:
        return None
    
    await db.delete(trade)
    await db.commit()
    return trade


async def get_sector_summary(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    transaction_type: Optional[TransactionTypeEnum] = None,
    min_value: Optional[float] = 1000000.0,  # Default $1M
    limit_per_sector: int = 3
) -> List[SectorTradeSummary]:
    """
    Get summary of insider trades by sector
    """
    # This is a placeholder implementation
    # In a real application, this would:
    # 1. Query the database to get the total trades and total value by sector
    # 2. Query the database to get the largest trades by sector
    # 3. Combine the results into SectorTradeSummary objects
    
    # For now, we'll return an empty list
    return []


async def process_filing_trades(
    db: AsyncSession, filing_id: int
) -> List[InsiderTrade]:
    """
    Process a filing to extract and create insider trades
    """
    # This is a placeholder implementation
    # In a real application, this would:
    # 1. Get the filing from the database
    # 2. Parse the filing content to extract insider trades
    # 3. Create or update the insider in the database
    # 4. Create the insider trades in the database
    # 5. Mark the filing as processed
    # 6. Generate notifications for significant trades
    # 7. Return the created trades
    
    # For now, we'll simulate creating a trade and generating notifications
    filing = await db.get(Filing, filing_id)
    if not filing:
        return []
    
    # Create a sample trade for demonstration
    trade_in = InsiderTradeCreate(
        filing_id=filing_id,
        insider_id=1,  # Placeholder
        company_id=1,  # Placeholder
        transaction_date=datetime.now().date(),
        transaction_type=TransactionTypeEnum.PURCHASE,
        shares_traded=1000,
        price_per_share=100.0,
        total_value=100000.0,
        shares_owned_after=5000,
        direct_or_indirect="D",
        security_type="Common Stock"
    )
    
    # Create the trade
    trade = await create_trade(db, trade_in)
    
    # Generate notifications for this trade if it's significant
    if trade.total_value >= 1000000.0:  # $1M threshold for significant trades
        await process_trade_notifications(db, trade.id)
    
    return [trade]
