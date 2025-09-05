"""
CRUD operations for market data models
"""
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any, Union, Tuple

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.market_data import (
    MarketDataSource, MarketDataSubscription, Quote, Trade, Bar,
    DataSourceStatus
)
from app.schemas.market_data import (
    MarketDataSourceCreate, MarketDataSourceUpdate,
    MarketDataSubscriptionCreate, MarketDataSubscriptionUpdate
)


class CRUDMarketDataSource(CRUDBase[MarketDataSource, MarketDataSourceCreate, MarketDataSourceUpdate]):
    """CRUD operations for market data sources"""
    
    async def create(
        self, db: AsyncSession, *, obj_in: MarketDataSourceCreate
    ) -> MarketDataSource:
        """Create a new market data source"""
        db_obj = MarketDataSource(
            id=str(uuid.uuid4()),
            name=obj_in.name,
            source_type=obj_in.source_type,
            status=DataSourceStatus.INACTIVE,
            api_key=obj_in.api_key,
            api_secret=obj_in.api_secret,
            base_url=obj_in.base_url,
            websocket_url=obj_in.websocket_url,
            config=obj_in.config,
            is_connected=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update_status(
        self, db: AsyncSession, *, db_obj: MarketDataSource,
        status: str, error_message: Optional[str] = None
    ) -> MarketDataSource:
        """Update market data source status"""
        db_obj.status = status
        db_obj.error_message = error_message
        db_obj.updated_at = datetime.utcnow()
        
        if status == DataSourceStatus.ACTIVE:
            db_obj.is_connected = True
            db_obj.last_connected_at = datetime.utcnow()
        elif status in [DataSourceStatus.INACTIVE, DataSourceStatus.ERROR]:
            db_obj.is_connected = False
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_by_source_type(
        self, db: AsyncSession, *, source_type: str
    ) -> List[MarketDataSource]:
        """Get market data sources by source type"""
        result = await db.execute(
            select(MarketDataSource)
            .where(MarketDataSource.source_type == source_type)
        )
        return result.scalars().all()
    
    async def get_active_sources(
        self, db: AsyncSession
    ) -> List[MarketDataSource]:
        """Get all active market data sources"""
        result = await db.execute(
            select(MarketDataSource)
            .where(MarketDataSource.status == DataSourceStatus.ACTIVE)
        )
        return result.scalars().all()


class CRUDMarketDataSubscription(CRUDBase[MarketDataSubscription, MarketDataSubscriptionCreate, MarketDataSubscriptionUpdate]):
    """CRUD operations for market data subscriptions"""
    
    async def create(
        self, db: AsyncSession, *, obj_in: MarketDataSubscriptionCreate, user_id: int
    ) -> MarketDataSubscription:
        """Create a new market data subscription"""
        db_obj = MarketDataSubscription(
            id=str(uuid.uuid4()),
            user_id=user_id,
            data_source_id=obj_in.data_source_id,
            symbol=obj_in.symbol,
            data_type=obj_in.data_type,
            frequency=obj_in.frequency,
            is_active=obj_in.is_active,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_by_user(
        self, db: AsyncSession, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> Tuple[List[MarketDataSubscription], int]:
        """Get all subscriptions for a user"""
        # Get total count
        result = await db.execute(
            select(func.count())
            .select_from(MarketDataSubscription)
            .where(MarketDataSubscription.user_id == user_id)
        )
        total = result.scalar_one()
        
        # Get subscriptions
        result = await db.execute(
            select(MarketDataSubscription)
            .where(MarketDataSubscription.user_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all(), total
    
    async def get_by_symbol(
        self, db: AsyncSession, *, user_id: int, symbol: str
    ) -> List[MarketDataSubscription]:
        """Get all subscriptions for a user and symbol"""
        result = await db.execute(
            select(MarketDataSubscription)
            .where(
                and_(
                    MarketDataSubscription.user_id == user_id,
                    MarketDataSubscription.symbol == symbol
                )
            )
        )
        return result.scalars().all()
    
    async def get_active_subscriptions(
        self, db: AsyncSession, *, data_source_id: Optional[str] = None
    ) -> List[MarketDataSubscription]:
        """Get all active subscriptions, optionally filtered by data source"""
        query = select(MarketDataSubscription).where(MarketDataSubscription.is_active == True)
        
        if data_source_id:
            query = query.where(MarketDataSubscription.data_source_id == data_source_id)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def update_last_data(
        self, db: AsyncSession, *, db_obj: MarketDataSubscription
    ) -> MarketDataSubscription:
        """Update last data timestamp"""
        db_obj.last_data_at = datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


class CRUDQuote(CRUDBase[Quote, None, None]):
    """CRUD operations for quotes"""
    
    async def create_quote(
        self, db: AsyncSession, *,
        symbol: str, bid_price: float, ask_price: float,
        bid_size: int, ask_size: int, timestamp: datetime,
        source: str, source_timestamp: Optional[datetime] = None
    ) -> Quote:
        """Create a new quote"""
        db_obj = Quote(
            id=str(uuid.uuid4()),
            symbol=symbol,
            bid_price=bid_price,
            ask_price=ask_price,
            bid_size=bid_size,
            ask_size=ask_size,
            timestamp=timestamp,
            source=source,
            source_timestamp=source_timestamp or timestamp,
            created_at=datetime.utcnow()
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_latest_quotes(
        self, db: AsyncSession, *, symbols: List[str]
    ) -> Dict[str, Quote]:
        """Get latest quotes for multiple symbols"""
        result = {}
        
        for symbol in symbols:
            quote_result = await db.execute(
                select(Quote)
                .where(Quote.symbol == symbol)
                .order_by(Quote.timestamp.desc())
                .limit(1)
            )
            quote = quote_result.scalar_one_or_none()
            if quote:
                result[symbol] = quote
        
        return result
    
    async def get_quotes_by_time_range(
        self, db: AsyncSession, *,
        symbol: str, start_time: datetime, end_time: datetime,
        skip: int = 0, limit: int = 100
    ) -> Tuple[List[Quote], int]:
        """Get quotes for a symbol within a time range"""
        # Get total count
        result = await db.execute(
            select(func.count())
            .select_from(Quote)
            .where(
                and_(
                    Quote.symbol == symbol,
                    Quote.timestamp >= start_time,
                    Quote.timestamp <= end_time
                )
            )
        )
        total = result.scalar_one()
        
        # Get quotes
        result = await db.execute(
            select(Quote)
            .where(
                and_(
                    Quote.symbol == symbol,
                    Quote.timestamp >= start_time,
                    Quote.timestamp <= end_time
                )
            )
            .order_by(Quote.timestamp.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all(), total


class CRUDTrade(CRUDBase[Trade, None, None]):
    """CRUD operations for trades"""
    
    async def create_trade(
        self, db: AsyncSession, *,
        symbol: str, price: float, size: int, timestamp: datetime,
        source: str, exchange: Optional[str] = None,
        source_timestamp: Optional[datetime] = None
    ) -> Trade:
        """Create a new trade"""
        db_obj = Trade(
            id=str(uuid.uuid4()),
            symbol=symbol,
            price=price,
            size=size,
            exchange=exchange,
            timestamp=timestamp,
            source=source,
            source_timestamp=source_timestamp or timestamp,
            created_at=datetime.utcnow()
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_latest_trades(
        self, db: AsyncSession, *, symbols: List[str], limit: int = 1
    ) -> Dict[str, List[Trade]]:
        """Get latest trades for multiple symbols"""
        result = {}
        
        for symbol in symbols:
            trade_result = await db.execute(
                select(Trade)
                .where(Trade.symbol == symbol)
                .order_by(Trade.timestamp.desc())
                .limit(limit)
            )
            trades = trade_result.scalars().all()
            if trades:
                result[symbol] = trades
        
        return result
    
    async def get_trades_by_time_range(
        self, db: AsyncSession, *,
        symbol: str, start_time: datetime, end_time: datetime,
        skip: int = 0, limit: int = 100
    ) -> Tuple[List[Trade], int]:
        """Get trades for a symbol within a time range"""
        # Get total count
        result = await db.execute(
            select(func.count())
            .select_from(Trade)
            .where(
                and_(
                    Trade.symbol == symbol,
                    Trade.timestamp >= start_time,
                    Trade.timestamp <= end_time
                )
            )
        )
        total = result.scalar_one()
        
        # Get trades
        result = await db.execute(
            select(Trade)
            .where(
                and_(
                    Trade.symbol == symbol,
                    Trade.timestamp >= start_time,
                    Trade.timestamp <= end_time
                )
            )
            .order_by(Trade.timestamp.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all(), total


class CRUDBar(CRUDBase[Bar, None, None]):
    """CRUD operations for bars/candles"""
    
    async def create_bar(
        self, db: AsyncSession, *,
        symbol: str, open: float, high: float, low: float, close: float,
        volume: int, timestamp: datetime, frequency: str, source: str,
        source_timestamp: Optional[datetime] = None
    ) -> Bar:
        """Create a new bar/candle"""
        db_obj = Bar(
            id=str(uuid.uuid4()),
            symbol=symbol,
            open=open,
            high=high,
            low=low,
            close=close,
            volume=volume,
            timestamp=timestamp,
            frequency=frequency,
            source=source,
            source_timestamp=source_timestamp or timestamp,
            created_at=datetime.utcnow()
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get_latest_bars(
        self, db: AsyncSession, *, symbols: List[str], frequency: str
    ) -> Dict[str, Bar]:
        """Get latest bars for multiple symbols"""
        result = {}
        
        for symbol in symbols:
            bar_result = await db.execute(
                select(Bar)
                .where(
                    and_(
                        Bar.symbol == symbol,
                        Bar.frequency == frequency
                    )
                )
                .order_by(Bar.timestamp.desc())
                .limit(1)
            )
            bar = bar_result.scalar_one_or_none()
            if bar:
                result[symbol] = bar
        
        return result
    
    async def get_bars_by_time_range(
        self, db: AsyncSession, *,
        symbol: str, frequency: str, start_time: datetime, end_time: datetime,
        skip: int = 0, limit: int = 100
    ) -> Tuple[List[Bar], int]:
        """Get bars for a symbol within a time range"""
        # Get total count
        result = await db.execute(
            select(func.count())
            .select_from(Bar)
            .where(
                and_(
                    Bar.symbol == symbol,
                    Bar.frequency == frequency,
                    Bar.timestamp >= start_time,
                    Bar.timestamp <= end_time
                )
            )
        )
        total = result.scalar_one()
        
        # Get bars
        result = await db.execute(
            select(Bar)
            .where(
                and_(
                    Bar.symbol == symbol,
                    Bar.frequency == frequency,
                    Bar.timestamp >= start_time,
                    Bar.timestamp <= end_time
                )
            )
            .order_by(Bar.timestamp.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all(), total


# Create CRUD instances
market_data_source = CRUDMarketDataSource(MarketDataSource)
market_data_subscription = CRUDMarketDataSubscription(MarketDataSubscription)
quote = CRUDQuote(Quote)
trade = CRUDTrade(Trade)
bar = CRUDBar(Bar)
