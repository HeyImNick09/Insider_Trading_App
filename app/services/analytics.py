"""
Analytics service for insider trading data analysis.
Provides sector-based analytics and insights on Form 4 filings.
"""
import json
import logging
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union, Any

import numpy as np
import pandas as pd
from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.models.insider_trading import (
    Alert, Company, Filing, Insider, Sector, Transaction, TransactionCode
)
from app.schemas.analytics import (
    AnalyticsRequest, AnalyticsDashboard, SectorAnalytics,
    CompanyAnalytics, InsiderAnalytics, TimeSeries, TimeSeriesPoint
)
from app.utils.db import get_db

logger = logging.getLogger(__name__)


async def get_analytics_dashboard(
    db: AsyncSession, request: AnalyticsRequest
) -> AnalyticsDashboard:
    """
    Get analytics dashboard with customizable filters
    """
    # Check cache first
    cache_key = f"dashboard:{request.model_dump_json()}"
    cached_data = await get_cache(db, cache_key)
    if cached_data:
        return AnalyticsDashboard(**cached_data)
    
    # If not in cache, compute analytics
    # This is a placeholder implementation
    # In a real application, this would:
    # 1. Query the database to get the total trades, total value, etc.
    # 2. Query the database to get the recent trades
    # 3. Query the database to get the sector breakdown
    # 4. Query the database to get the top companies
    # 5. Query the database to get the top insiders
    # 6. Query the database to get the time series data
    # 7. Combine the results into an AnalyticsDashboard object
    # 8. Cache the results
    
    # For now, we'll return a placeholder dashboard
    dashboard = AnalyticsDashboard(
        total_trades=0,
        total_value=0,
        total_companies=0,
        total_insiders=0,
        recent_trades=[],
        sector_breakdown={},
        top_companies=[],
        top_insiders=[],
        time_series={}
    )
    
    # Cache the results
    await set_cache(db, cache_key, dashboard.model_dump(), timedelta(hours=1))
    
    return dashboard


async def get_sector_analytics(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: Optional[List[str]] = None,
    transaction_codes: Optional[List[str]] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None
) -> List[Dict[str, Any]]:
    """
    Get analytics for sectors with optional filters.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        sectors: Optional list of sectors to include
        transaction_codes: Optional list of transaction codes to include
        min_value: Optional minimum transaction value
        max_value: Optional maximum transaction value
        
    Returns:
        List of sector analytics data
    """
    # Set default dates if not provided
    if not start_date:
        start_date = datetime.now() - timedelta(days=30)
    if not end_date:
        end_date = datetime.now()
    
    # Build the query
    query = (
        select(Company.sector, func.count(Transaction.id).label("transaction_count"),
               func.sum(Transaction.total_value).label("total_value"),
               func.avg(Transaction.total_value).label("avg_value"),
               func.max(Transaction.total_value).label("max_value"),
               func.min(Transaction.total_value).label("min_value"))
        .join(Filing, Company.id == Filing.company_id)
        .join(Transaction, Filing.id == Transaction.filing_id)
        .where(Filing.filing_date.between(start_date, end_date))
        .group_by(Company.sector)
        .order_by(desc("total_value"))
    )
    
    # Apply filters
    if sectors:
        query = query.where(Company.sector.in_(sectors))
    
    if transaction_codes:
        query = query.where(Transaction.transaction_code.in_(transaction_codes))
    
    if min_value is not None:
        query = query.where(Transaction.total_value >= min_value)
    
    if max_value is not None:
        query = query.where(Transaction.total_value <= max_value)
    
    # Execute query
    result = await db.execute(query)
    rows = result.all()
    
    # Format results
    sector_analytics = []
    for row in rows:
        sector_analytics.append({
            "sector": row.sector,
            "transaction_count": row.transaction_count,
            "total_value": float(row.total_value) if row.total_value else 0.0,
            "avg_value": float(row.avg_value) if row.avg_value else 0.0,
            "max_value": float(row.max_value) if row.max_value else 0.0,
            "min_value": float(row.min_value) if row.min_value else 0.0,
        })
    
    return sector_analytics


async def get_company_analytics(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: Optional[List[SectorEnum]] = None,
    companies: Optional[List[int]] = None,
    transaction_types: Optional[List[TransactionTypeEnum]] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    limit: int = 10
) -> List[CompanyAnalytics]:
    """
    Get analytics for companies with optional filters
    """
    # Check cache first
    cache_key = f"company_analytics:{start_date}:{end_date}:{sectors}:{companies}:{transaction_types}:{min_value}:{max_value}:{limit}"
    cached_data = await get_cache(db, cache_key)
    if cached_data:
        return [CompanyAnalytics(**item) for item in cached_data]
    
    # If not in cache, compute analytics
    # This is a placeholder implementation
    # In a real application, this would:
    # 1. Query the database to get the trades by company
    # 2. Compute the analytics for each company
    # 3. Cache the results
    
    # For now, we'll return an empty list
    result = []
    
    # Cache the results
    await set_cache(db, cache_key, [item.model_dump() for item in result], timedelta(hours=1))
    
    return result


async def get_insider_analytics(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: Optional[List[SectorEnum]] = None,
    companies: Optional[List[int]] = None,
    insiders: Optional[List[int]] = None,
    transaction_types: Optional[List[TransactionTypeEnum]] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    limit: int = 10
) -> List[InsiderAnalytics]:
    """
    Get analytics for insiders with optional filters
    """
    # Check cache first
    cache_key = f"insider_analytics:{start_date}:{end_date}:{sectors}:{companies}:{insiders}:{transaction_types}:{min_value}:{max_value}:{limit}"
    cached_data = await get_cache(db, cache_key)
    if cached_data:
        return [InsiderAnalytics(**item) for item in cached_data]
    
    # If not in cache, compute analytics
    # This is a placeholder implementation
    # In a real application, this would:
    # 1. Query the database to get the trades by insider
    # 2. Compute the analytics for each insider
    # 3. Cache the results
    
    # For now, we'll return an empty list
    result = []
    
    # Cache the results
    await set_cache(db, cache_key, [item.model_dump() for item in result], timedelta(hours=1))
    
    return result


async def get_top_trades_by_sector(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit_per_sector: int = 3,
    min_value: Optional[float] = None,
    include_sectors: Optional[List[str]] = None,
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Get the top trades by sector based on transaction value.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        limit_per_sector: Number of top trades to return per sector
        min_value: Optional minimum transaction value
        include_sectors: Optional list of sectors to include (defaults to Technology, Medicine, Real Estate)
        
    Returns:
        Dictionary mapping sectors to lists of top trades
    """
    # Set default dates if not provided
    if not start_date:
        start_date = datetime.now() - timedelta(days=30)
    if not end_date:
        end_date = datetime.now()
        
    # Default sectors to include
    if not include_sectors:
        include_sectors = ["Technology", "Medicine", "Real Estate"]
        
    result = {}
    
    # Process each sector
    for sector in include_sectors:
        # Build query for this sector
        query = (
            select(Transaction, Company, Filing, Insider)
            .join(Filing, Transaction.filing_id == Filing.id)
            .join(Company, Filing.company_id == Company.id)
            .join(Insider, Filing.insider_id == Insider.id)
            .where(
                and_(
                    Company.sector == sector,
                    Filing.filing_date.between(start_date, end_date)
                )
            )
            .order_by(desc(Transaction.total_value))
            .limit(limit_per_sector)
        )
        
        # Apply minimum value filter if provided
        if min_value is not None:
            query = query.where(Transaction.total_value >= min_value)
            
        # Execute query
        rows = await db.execute(query)
        trades = []
        
        # Format results
        for transaction, company, filing, insider in rows:
            trades.append({
                "transaction_id": transaction.id,
                "company_name": company.name,
                "company_cik": company.cik,
                "ticker": company.ticker,
                "insider_name": insider.name,
                "insider_title": insider.title,
                "transaction_date": transaction.transaction_date.strftime("%Y-%m-%d") if transaction.transaction_date else None,
                "transaction_code": transaction.transaction_code.value if transaction.transaction_code else None,
                "security_title": transaction.security_title,
                "shares": float(transaction.shares) if transaction.shares else 0.0,
                "price_per_share": float(transaction.price_per_share) if transaction.price_per_share else 0.0,
                "total_value": float(transaction.total_value) if transaction.total_value else 0.0,
                "filing_date": filing.filing_date.strftime("%Y-%m-%d"),
                "filing_url": filing.document_url,
            })
            
        result[sector] = trades
        
    return result


async def get_cache(db: AsyncSession, cache_key: str) -> Optional[Dict[str, Any]]:
    """
    Get data from analytics cache
    """
    query = (
        select(AnalyticsCache)
        .where(
            and_(
                AnalyticsCache.cache_key == cache_key,
                AnalyticsCache.expires_at > datetime.utcnow()
            )
        )
    )
    result = await db.execute(query)
    cache_entry = result.scalars().first()
    
    if cache_entry:
        return cache_entry.data
    return None


async def analyze_company_size_distribution(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: Optional[List[str]] = None,
    size_brackets: Optional[List[Tuple[float, float]]] = None,
) -> Dict[str, Dict[str, Any]]:
    """
    Analyze insider trading patterns by company size within sectors.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        sectors: Optional list of sectors to include
        size_brackets: Optional list of company size brackets as tuples (min_value, max_value)
                      in billions of dollars. If None, default brackets will be used.
        
    Returns:
        Dictionary mapping sectors to company size distribution data
    """
    # Set default dates if not provided
    if not start_date:
        start_date = datetime.now() - timedelta(days=365)  # Default to 1 year
    if not end_date:
        end_date = datetime.now()
        
    # Default sectors to include
    if not sectors:
        sectors = ["Technology", "Medicine", "Real Estate"]
        
    # Default company size brackets in billions of dollars
    if not size_brackets:
        size_brackets = [
            (0, 1),       # Small cap: < $1B
            (1, 10),      # Mid cap: $1B - $10B
            (10, 50),     # Large cap: $10B - $50B
            (50, 100),    # Mega cap: $50B - $100B
            (100, float('inf'))  # Ultra cap: > $100B
        ]
    
    # Size bracket labels
    bracket_labels = [
        "Small Cap (<$1B)",
        "Mid Cap ($1B-$10B)",
        "Large Cap ($10B-$50B)",
        "Mega Cap ($50B-$100B)",
        "Ultra Cap (>$100B)"
    ]
    
    result = {}
    
    # Process each sector
    for sector in sectors:
        # Initialize data structure for this sector
        sector_data = {
            "total_transactions": 0,
            "total_value": 0.0,
            "size_distribution": {},
            "transaction_types": {}
        }
        
        # Initialize size brackets
        for i, (min_val, max_val) in enumerate(size_brackets):
            bracket_key = bracket_labels[i]
            sector_data["size_distribution"][bracket_key] = {
                "transaction_count": 0,
                "total_value": 0.0,
                "buy_count": 0,
                "sell_count": 0,
                "buy_value": 0.0,
                "sell_value": 0.0
            }
        
        # Query for companies in this sector with their market cap
        companies_query = (
            select(Company)
            .where(Company.sector == sector)
        )
        companies_result = await db.execute(companies_query)
        companies = companies_result.scalars().all()
        
        # Process each company
        for company in companies:
            # Determine company size bracket
            market_cap = company.market_cap if company.market_cap else 0
            market_cap_billions = market_cap / 1_000_000_000  # Convert to billions
            
            bracket_key = None
            for i, (min_val, max_val) in enumerate(size_brackets):
                if min_val <= market_cap_billions < max_val:
                    bracket_key = bracket_labels[i]
                    break
            
            if not bracket_key:
                continue  # Skip if company doesn't fit any bracket
            
            # Query transactions for this company
            transactions_query = (
                select(Transaction, Filing)
                .join(Filing, Transaction.filing_id == Filing.id)
                .where(
                    and_(
                        Filing.company_id == company.id,
                        Filing.filing_date.between(start_date, end_date)
                    )
                )
            )
            transactions_result = await db.execute(transactions_query)
            transactions_data = transactions_result.all()
            
            # Process transactions
            for transaction, filing in transactions_data:
                # Update total counts
                sector_data["total_transactions"] += 1
                sector_data["total_value"] += float(transaction.total_value) if transaction.total_value else 0
                
                # Update size bracket data
                sector_data["size_distribution"][bracket_key]["transaction_count"] += 1
                sector_data["size_distribution"][bracket_key]["total_value"] += float(transaction.total_value) if transaction.total_value else 0
                
                # Track buy vs sell
                is_buy = transaction.transaction_code in ["P", "A"]
                is_sell = transaction.transaction_code in ["S", "D"]
                
                if is_buy:
                    sector_data["size_distribution"][bracket_key]["buy_count"] += 1
                    sector_data["size_distribution"][bracket_key]["buy_value"] += float(transaction.total_value) if transaction.total_value else 0
                elif is_sell:
                    sector_data["size_distribution"][bracket_key]["sell_count"] += 1
                    sector_data["size_distribution"][bracket_key]["sell_value"] += float(transaction.total_value) if transaction.total_value else 0
                
                # Track transaction types
                tx_code = transaction.transaction_code
                if tx_code not in sector_data["transaction_types"]:
                    sector_data["transaction_types"][tx_code] = {
                        "count": 0,
                        "value": 0.0
                    }
                sector_data["transaction_types"][tx_code]["count"] += 1
                sector_data["transaction_types"][tx_code]["value"] += float(transaction.total_value) if transaction.total_value else 0
        
        result[sector] = sector_data
    
    return result


async def analyze_sector_trends(
    db: AsyncSession,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sectors: Optional[List[str]] = None,
    interval: str = "month",  # 'day', 'week', 'month', 'quarter', 'year'
) -> Dict[str, List[Dict[str, Any]]]:

    """
    Analyze sector trends over time.
    
    Args:
        db: Database session
        start_date: Optional start date for filtering
        end_date: Optional end date for filtering
        sectors: Optional list of sectors to include
        interval: Time interval for grouping data ('day', 'week', 'month', 'quarter', 'year')
        
    Returns:
        Dictionary mapping sectors to lists of time series data points
    """
    # Set default dates if not provided
    if not start_date:
        start_date = datetime.now() - timedelta(days=365)  # Default to 1 year
    if not end_date:
        end_date = datetime.now()
        
    # Default sectors to include
    if not sectors:
        sectors = ["Technology", "Medicine", "Real Estate"]
    
    # Define SQL date truncation function based on interval
    if interval == "day":
        date_trunc = func.date_trunc('day', Filing.filing_date)
    elif interval == "week":
        date_trunc = func.date_trunc('week', Filing.filing_date)
    elif interval == "month":
        date_trunc = func.date_trunc('month', Filing.filing_date)
    elif interval == "quarter":
        date_trunc = func.date_trunc('quarter', Filing.filing_date)
    elif interval == "year":
        date_trunc = func.date_trunc('year', Filing.filing_date)
    else:
        date_trunc = func.date_trunc('month', Filing.filing_date)  # Default to month
    
    result = {}
    
    # Process each sector
    for sector in sectors:
        # Build query for this sector's time series
        query = (
            select(
                date_trunc.label("period"),
                func.count(Transaction.id).label("transaction_count"),
                func.sum(Transaction.total_value).label("total_value"),
                func.avg(Transaction.total_value).label("avg_value")
            )
            .join(Filing, Transaction.filing_id == Filing.id)
            .join(Company, Filing.company_id == Company.id)
            .where(
                and_(
                    Company.sector == sector,
                    Filing.filing_date.between(start_date, end_date)
                )
            )
            .group_by("period")
            .order_by("period")
        )
        
        # Execute query
        rows = await db.execute(query)
        time_series = []
        
        # Format results
        for row in rows:
            time_series.append({
                "date": row.period.strftime("%Y-%m-%d"),
                "transaction_count": row.transaction_count,
                "total_value": float(row.total_value) if row.total_value else 0.0,
                "avg_value": float(row.avg_value) if row.avg_value else 0.0,
            })
            
        result[sector] = time_series
        
    return result


async def set_cache(
    db: AsyncSession, 
    cache_key: str, 
    data: Dict[str, Any], 
    expires_delta: timedelta
) -> None:
    """
    Set data in analytics cache
    """
    # Check if cache entry already exists
    query = select(AnalyticsCache).where(AnalyticsCache.cache_key == cache_key)
    result = await db.execute(query)
    cache_entry = result.scalars().first()
    
    expires_at = datetime.utcnow() + expires_delta
    
    if cache_entry:
        # Update existing cache entry
        cache_entry.data = data
        cache_entry.expires_at = expires_at
    else:
        # Create new cache entry
        cache_entry = AnalyticsCache(
            cache_key=cache_key,
            data=data,
            expires_at=expires_at
        )
        db.add(cache_entry)
    
    await db.commit()
