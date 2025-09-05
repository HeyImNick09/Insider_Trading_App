from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import InsiderTrade, Company, Insider, Filing
from app.schemas.visualization import (
    TimeSeriesData,
    SectorDistributionData,
    InsiderActivityData,
    CompanyTradeSummary,
    TradingVolumeData
)


class VisualizationService:
    """Service for generating data visualizations for insider trading data"""
    
    @staticmethod
    async def get_time_series_data(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        sector: Optional[str] = None,
        transaction_type: Optional[str] = None
    ) -> TimeSeriesData:
        """
        Generate time series data for insider trades
        
        Args:
            db: Database session
            start_date: Start date for data range
            end_date: End date for data range
            sector: Filter by sector
            transaction_type: Filter by transaction type (PURCHASE or SALE)
            
        Returns:
            TimeSeriesData object with dates and values
        """
        if not start_date:
            start_date = datetime.now() - timedelta(days=90)
            
        if not end_date:
            end_date = datetime.now()
            
        # Build query with filters
        query = (
            select(
                func.date_trunc('day', InsiderTrade.transaction_date).label('date'),
                func.sum(InsiderTrade.total_value).label('value'),
                InsiderTrade.transaction_type
            )
            .join(Company, InsiderTrade.company_id == Company.id)
            .where(
                InsiderTrade.transaction_date.between(start_date, end_date)
            )
            .group_by(
                func.date_trunc('day', InsiderTrade.transaction_date),
                InsiderTrade.transaction_type
            )
            .order_by(func.date_trunc('day', InsiderTrade.transaction_date))
        )
        
        # Apply optional filters
        if sector:
            query = query.where(Company.sector == sector)
            
        if transaction_type:
            query = query.where(InsiderTrade.transaction_type == transaction_type)
            
        result = await db.execute(query)
        rows = result.all()
        
        # Process data for visualization
        dates = []
        purchase_values = []
        sale_values = []
        
        date_dict = {}
        for row in rows:
            date_str = row.date.strftime('%Y-%m-%d')
            if date_str not in date_dict:
                date_dict[date_str] = {'PURCHASE': 0, 'SALE': 0}
            
            date_dict[date_str][row.transaction_type] = float(row.value)
        
        # Sort dates and prepare series data
        sorted_dates = sorted(date_dict.keys())
        for date in sorted_dates:
            dates.append(date)
            purchase_values.append(date_dict[date]['PURCHASE'])
            sale_values.append(date_dict[date]['SALE'])
            
        return TimeSeriesData(
            dates=dates,
            purchase_values=purchase_values,
            sale_values=sale_values
        )
    
    @staticmethod
    async def get_sector_distribution(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        transaction_type: Optional[str] = None,
        limit: int = 10
    ) -> SectorDistributionData:
        """
        Get distribution of insider trading by sector
        
        Args:
            db: Database session
            start_date: Start date for data range
            end_date: End date for data range
            transaction_type: Filter by transaction type
            limit: Maximum number of sectors to return
            
        Returns:
            SectorDistributionData with sectors and values
        """
        if not start_date:
            start_date = datetime.now() - timedelta(days=90)
            
        if not end_date:
            end_date = datetime.now()
            
        # Build query with filters
        query = (
            select(
                Company.sector,
                func.sum(InsiderTrade.total_value).label('value')
            )
            .join(Company, InsiderTrade.company_id == Company.id)
            .where(
                InsiderTrade.transaction_date.between(start_date, end_date)
            )
            .group_by(Company.sector)
            .order_by(desc('value'))
            .limit(limit)
        )
        
        # Apply optional transaction type filter
        if transaction_type:
            query = query.where(InsiderTrade.transaction_type == transaction_type)
            
        result = await db.execute(query)
        rows = result.all()
        
        sectors = []
        values = []
        
        for row in rows:
            sectors.append(row.sector)
            values.append(float(row.value))
            
        return SectorDistributionData(
            sectors=sectors,
            values=values
        )
    
    @staticmethod
    async def get_insider_activity(
        db: AsyncSession,
        company_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 10
    ) -> InsiderActivityData:
        """
        Get insider activity data for visualization
        
        Args:
            db: Database session
            company_id: Filter by company ID
            start_date: Start date for data range
            end_date: End date for data range
            limit: Maximum number of insiders to return
            
        Returns:
            InsiderActivityData with insider names and trade values
        """
        if not start_date:
            start_date = datetime.now() - timedelta(days=90)
            
        if not end_date:
            end_date = datetime.now()
            
        # Build query with filters
        query = (
            select(
                Insider.name,
                Insider.title,
                func.sum(InsiderTrade.total_value).label('total_value'),
                func.count(InsiderTrade.id).label('trade_count')
            )
            .join(Insider, InsiderTrade.insider_id == Insider.id)
            .where(
                InsiderTrade.transaction_date.between(start_date, end_date)
            )
            .group_by(Insider.id, Insider.name, Insider.title)
            .order_by(desc('total_value'))
            .limit(limit)
        )
        
        # Apply optional company filter
        if company_id:
            query = query.where(InsiderTrade.company_id == company_id)
            
        result = await db.execute(query)
        rows = result.all()
        
        insider_names = []
        insider_titles = []
        trade_values = []
        trade_counts = []
        
        for row in rows:
            insider_names.append(row.name)
            insider_titles.append(row.title)
            trade_values.append(float(row.total_value))
            trade_counts.append(row.trade_count)
            
        return InsiderActivityData(
            insider_names=insider_names,
            insider_titles=insider_titles,
            trade_values=trade_values,
            trade_counts=trade_counts
        )
    
    @staticmethod
    async def get_company_trade_summary(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        sector: Optional[str] = None,
        limit: int = 10
    ) -> List[CompanyTradeSummary]:
        """
        Get summary of insider trading by company
        
        Args:
            db: Database session
            start_date: Start date for data range
            end_date: End date for data range
            sector: Filter by sector
            limit: Maximum number of companies to return
            
        Returns:
            List of CompanyTradeSummary objects
        """
        if not start_date:
            start_date = datetime.now() - timedelta(days=90)
            
        if not end_date:
            end_date = datetime.now()
            
        # Build query for purchase data
        purchase_query = (
            select(
                Company.id,
                Company.name,
                Company.ticker,
                Company.sector,
                func.sum(InsiderTrade.total_value).label('purchase_value'),
                func.count(InsiderTrade.id).label('purchase_count')
            )
            .join(Company, InsiderTrade.company_id == Company.id)
            .where(
                and_(
                    InsiderTrade.transaction_date.between(start_date, end_date),
                    InsiderTrade.transaction_type == 'PURCHASE'
                )
            )
            .group_by(Company.id, Company.name, Company.ticker, Company.sector)
        )
        
        # Build query for sale data
        sale_query = (
            select(
                Company.id,
                func.sum(InsiderTrade.total_value).label('sale_value'),
                func.count(InsiderTrade.id).label('sale_count')
            )
            .join(Company, InsiderTrade.company_id == Company.id)
            .where(
                and_(
                    InsiderTrade.transaction_date.between(start_date, end_date),
                    InsiderTrade.transaction_type == 'SALE'
                )
            )
            .group_by(Company.id)
        )
        
        # Apply optional sector filter
        if sector:
            purchase_query = purchase_query.where(Company.sector == sector)
            sale_query = sale_query.where(Company.sector == sector)
            
        # Execute queries
        purchase_result = await db.execute(purchase_query)
        purchase_rows = purchase_result.all()
        
        sale_result = await db.execute(sale_query)
        sale_rows = {row.id: row for row in sale_result.all()}
        
        # Combine data
        company_summaries = []
        for row in purchase_rows:
            sale_data = sale_rows.get(row.id, None)
            
            sale_value = float(sale_data.sale_value) if sale_data else 0
            sale_count = sale_data.sale_count if sale_data else 0
            
            net_value = float(row.purchase_value) - sale_value
            
            company_summaries.append(
                CompanyTradeSummary(
                    company_id=row.id,
                    company_name=row.name,
                    ticker=row.ticker,
                    sector=row.sector,
                    purchase_value=float(row.purchase_value),
                    sale_value=sale_value,
                    net_value=net_value,
                    purchase_count=row.purchase_count,
                    sale_count=sale_count,
                    total_trades=row.purchase_count + sale_count
                )
            )
        
        # Sort by net value and limit results
        company_summaries.sort(key=lambda x: abs(x.net_value), reverse=True)
        return company_summaries[:limit]
    
    @staticmethod
    async def get_trading_volume_data(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        interval: str = 'day'
    ) -> TradingVolumeData:
        """
        Get trading volume data over time
        
        Args:
            db: Database session
            start_date: Start date for data range
            end_date: End date for data range
            interval: Time interval for grouping (day, week, month)
            
        Returns:
            TradingVolumeData with dates, trade counts and values
        """
        if not start_date:
            start_date = datetime.now() - timedelta(days=90)
            
        if not end_date:
            end_date = datetime.now()
            
        # Determine truncation function based on interval
        trunc_function = func.date_trunc(interval, InsiderTrade.transaction_date)
        
        # Build query
        query = (
            select(
                trunc_function.label('date'),
                func.count(InsiderTrade.id).label('count'),
                func.sum(InsiderTrade.total_value).label('value')
            )
            .where(
                InsiderTrade.transaction_date.between(start_date, end_date)
            )
            .group_by(trunc_function)
            .order_by(trunc_function)
        )
        
        result = await db.execute(query)
        rows = result.all()
        
        dates = []
        counts = []
        values = []
        
        for row in rows:
            dates.append(row.date.strftime('%Y-%m-%d'))
            counts.append(row.count)
            values.append(float(row.value))
            
        return TradingVolumeData(
            dates=dates,
            counts=counts,
            values=values
        )
