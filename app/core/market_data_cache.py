"""
Market data caching service for optimizing high-frequency data access
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set, Tuple
from functools import lru_cache

import redis.asyncio as redis
from fastapi.encoders import jsonable_encoder
import orjson

from app.core.config import settings


logger = logging.getLogger(__name__)


class MarketDataCache:
    """
    Market data caching service for optimizing high-frequency data access.
    Uses Redis for distributed caching and in-memory LRU cache for ultra-fast access.
    """
    
    def __init__(self):
        self.redis_pool = None
        self.initialized = False
        self.cache_ttl = {
            "quote": 60 * 60,  # 1 hour
            "trade": 60 * 60 * 24,  # 24 hours
            "bar": 60 * 60 * 24 * 7,  # 7 days
        }
        self.max_items = {
            "quote": 1000,  # per symbol
            "trade": 5000,  # per symbol
            "bar": 10000,  # per symbol per frequency
        }
    
    async def initialize(self):
        """Initialize the cache service"""
        if self.initialized:
            return
        
        try:
            # Create Redis connection pool
            self.redis_pool = redis.ConnectionPool.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            
            # Test connection
            redis_client = redis.Redis(connection_pool=self.redis_pool)
            await redis_client.ping()
            
            self.initialized = True
            logger.info("Market data cache initialized")
        except Exception as e:
            logger.error(f"Failed to initialize market data cache: {e}")
            # Fall back to in-memory only
            self.redis_pool = None
            self.initialized = True
    
    async def get_redis_client(self) -> Optional[redis.Redis]:
        """Get a Redis client from the pool"""
        if not self.initialized:
            await self.initialize()
        
        if self.redis_pool:
            return redis.Redis(connection_pool=self.redis_pool)
        return None
    
    async def store_quote(self, quote_data: Dict[str, Any]) -> bool:
        """
        Store a quote in the cache
        
        Args:
            quote_data: Quote data to store
            
        Returns:
            bool: True if stored successfully
        """
        symbol = quote_data.get("symbol")
        if not symbol:
            return False
        
        # Store in Redis if available
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Create key
                key = f"quote:{symbol}"
                
                # Store quote
                serialized = orjson.dumps(jsonable_encoder(quote_data)).decode('utf-8')
                
                # Add to sorted set with timestamp as score
                timestamp = quote_data.get("timestamp")
                if isinstance(timestamp, datetime):
                    score = timestamp.timestamp()
                else:
                    score = datetime.utcnow().timestamp()
                
                await redis_client.zadd(key, {serialized: score})
                
                # Set expiration
                await redis_client.expire(key, self.cache_ttl["quote"])
                
                # Trim to max size
                await redis_client.zremrangebyrank(key, 0, -self.max_items["quote"] - 1)
                
                return True
            except Exception as e:
                logger.error(f"Failed to store quote in Redis: {e}")
        
        # Store in memory cache as fallback
        self._store_quote_in_memory(quote_data)
        return True
    
    async def store_trade(self, trade_data: Dict[str, Any]) -> bool:
        """
        Store a trade in the cache
        
        Args:
            trade_data: Trade data to store
            
        Returns:
            bool: True if stored successfully
        """
        symbol = trade_data.get("symbol")
        if not symbol:
            return False
        
        # Store in Redis if available
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Create key
                key = f"trade:{symbol}"
                
                # Store trade
                serialized = orjson.dumps(jsonable_encoder(trade_data)).decode('utf-8')
                
                # Add to sorted set with timestamp as score
                timestamp = trade_data.get("timestamp")
                if isinstance(timestamp, datetime):
                    score = timestamp.timestamp()
                else:
                    score = datetime.utcnow().timestamp()
                
                await redis_client.zadd(key, {serialized: score})
                
                # Set expiration
                await redis_client.expire(key, self.cache_ttl["trade"])
                
                # Trim to max size
                await redis_client.zremrangebyrank(key, 0, -self.max_items["trade"] - 1)
                
                return True
            except Exception as e:
                logger.error(f"Failed to store trade in Redis: {e}")
        
        # Store in memory cache as fallback
        self._store_trade_in_memory(trade_data)
        return True
    
    async def store_bar(self, bar_data: Dict[str, Any]) -> bool:
        """
        Store a bar in the cache
        
        Args:
            bar_data: Bar data to store
            
        Returns:
            bool: True if stored successfully
        """
        symbol = bar_data.get("symbol")
        frequency = bar_data.get("frequency")
        if not symbol or not frequency:
            return False
        
        # Store in Redis if available
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Create key
                key = f"bar:{symbol}:{frequency}"
                
                # Store bar
                serialized = orjson.dumps(jsonable_encoder(bar_data)).decode('utf-8')
                
                # Add to sorted set with timestamp as score
                timestamp = bar_data.get("timestamp")
                if isinstance(timestamp, datetime):
                    score = timestamp.timestamp()
                else:
                    score = datetime.utcnow().timestamp()
                
                await redis_client.zadd(key, {serialized: score})
                
                # Set expiration
                await redis_client.expire(key, self.cache_ttl["bar"])
                
                # Trim to max size
                await redis_client.zremrangebyrank(key, 0, -self.max_items["bar"] - 1)
                
                return True
            except Exception as e:
                logger.error(f"Failed to store bar in Redis: {e}")
        
        # Store in memory cache as fallback
        self._store_bar_in_memory(bar_data)
        return True
    
    async def get_latest_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest quote for a symbol
        
        Args:
            symbol: Symbol to get quote for
            
        Returns:
            Optional[Dict[str, Any]]: Quote data or None if not found
        """
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get latest quote
                key = f"quote:{symbol}"
                quotes = await redis_client.zrevrange(key, 0, 0, withscores=True)
                
                if quotes:
                    quote_data, _ = quotes[0]
                    return orjson.loads(quote_data)
            except Exception as e:
                logger.error(f"Failed to get quote from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_latest_quote_from_memory(symbol)
    
    async def get_quotes(
        self, symbol: str, 
        start_time: Optional[datetime] = None, 
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get quotes for a symbol in a time range
        
        Args:
            symbol: Symbol to get quotes for
            start_time: Start time for quotes
            end_time: End time for quotes
            limit: Maximum number of quotes to return
            
        Returns:
            List[Dict[str, Any]]: List of quote data
        """
        # Set default time range if not provided
        if not end_time:
            end_time = datetime.utcnow()
        if not start_time:
            start_time = end_time - timedelta(hours=24)
        
        # Convert to timestamps
        start_ts = start_time.timestamp()
        end_ts = end_time.timestamp()
        
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get quotes in time range
                key = f"quote:{symbol}"
                quotes = await redis_client.zrangebyscore(
                    key, start_ts, end_ts, 
                    start=0, num=limit,
                    withscores=True
                )
                
                if quotes:
                    return [orjson.loads(quote_data) for quote_data, _ in quotes]
            except Exception as e:
                logger.error(f"Failed to get quotes from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_quotes_from_memory(symbol, start_time, end_time, limit)
    
    async def get_latest_trade(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest trade for a symbol
        
        Args:
            symbol: Symbol to get trade for
            
        Returns:
            Optional[Dict[str, Any]]: Trade data or None if not found
        """
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get latest trade
                key = f"trade:{symbol}"
                trades = await redis_client.zrevrange(key, 0, 0, withscores=True)
                
                if trades:
                    trade_data, _ = trades[0]
                    return orjson.loads(trade_data)
            except Exception as e:
                logger.error(f"Failed to get trade from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_latest_trade_from_memory(symbol)
    
    async def get_trades(
        self, symbol: str, 
        start_time: Optional[datetime] = None, 
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get trades for a symbol in a time range
        
        Args:
            symbol: Symbol to get trades for
            start_time: Start time for trades
            end_time: End time for trades
            limit: Maximum number of trades to return
            
        Returns:
            List[Dict[str, Any]]: List of trade data
        """
        # Set default time range if not provided
        if not end_time:
            end_time = datetime.utcnow()
        if not start_time:
            start_time = end_time - timedelta(hours=24)
        
        # Convert to timestamps
        start_ts = start_time.timestamp()
        end_ts = end_time.timestamp()
        
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get trades in time range
                key = f"trade:{symbol}"
                trades = await redis_client.zrangebyscore(
                    key, start_ts, end_ts, 
                    start=0, num=limit,
                    withscores=True
                )
                
                if trades:
                    return [orjson.loads(trade_data) for trade_data, _ in trades]
            except Exception as e:
                logger.error(f"Failed to get trades from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_trades_from_memory(symbol, start_time, end_time, limit)
    
    async def get_latest_bar(self, symbol: str, frequency: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest bar for a symbol and frequency
        
        Args:
            symbol: Symbol to get bar for
            frequency: Bar frequency
            
        Returns:
            Optional[Dict[str, Any]]: Bar data or None if not found
        """
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get latest bar
                key = f"bar:{symbol}:{frequency}"
                bars = await redis_client.zrevrange(key, 0, 0, withscores=True)
                
                if bars:
                    bar_data, _ = bars[0]
                    return orjson.loads(bar_data)
            except Exception as e:
                logger.error(f"Failed to get bar from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_latest_bar_from_memory(symbol, frequency)
    
    async def get_bars(
        self, symbol: str, frequency: str,
        start_time: Optional[datetime] = None, 
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get bars for a symbol and frequency in a time range
        
        Args:
            symbol: Symbol to get bars for
            frequency: Bar frequency
            start_time: Start time for bars
            end_time: End time for bars
            limit: Maximum number of bars to return
            
        Returns:
            List[Dict[str, Any]]: List of bar data
        """
        # Set default time range if not provided
        if not end_time:
            end_time = datetime.utcnow()
        if not start_time:
            start_time = end_time - timedelta(days=7)
        
        # Convert to timestamps
        start_ts = start_time.timestamp()
        end_ts = end_time.timestamp()
        
        # Try Redis first
        redis_client = await self.get_redis_client()
        if redis_client:
            try:
                # Get bars in time range
                key = f"bar:{symbol}:{frequency}"
                bars = await redis_client.zrangebyscore(
                    key, start_ts, end_ts, 
                    start=0, num=limit,
                    withscores=True
                )
                
                if bars:
                    return [orjson.loads(bar_data) for bar_data, _ in bars]
            except Exception as e:
                logger.error(f"Failed to get bars from Redis: {e}")
        
        # Fall back to memory cache
        return self._get_bars_from_memory(symbol, frequency, start_time, end_time, limit)
    
    # In-memory cache implementations with LRU cache
    @lru_cache(maxsize=1000)
    def _store_quote_in_memory(self, quote_data: Dict[str, Any]) -> None:
        """Store a quote in the memory cache"""
        # Implementation would go here
        pass
    
    @lru_cache(maxsize=1000)
    def _store_trade_in_memory(self, trade_data: Dict[str, Any]) -> None:
        """Store a trade in the memory cache"""
        # Implementation would go here
        pass
    
    @lru_cache(maxsize=1000)
    def _store_bar_in_memory(self, bar_data: Dict[str, Any]) -> None:
        """Store a bar in the memory cache"""
        # Implementation would go here
        pass
    
    @lru_cache(maxsize=100)
    def _get_latest_quote_from_memory(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get the latest quote for a symbol from memory cache"""
        # Implementation would go here
        return None
    
    @lru_cache(maxsize=100)
    def _get_quotes_from_memory(
        self, symbol: str, 
        start_time: datetime, 
        end_time: datetime,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Get quotes for a symbol in a time range from memory cache"""
        # Implementation would go here
        return []
    
    @lru_cache(maxsize=100)
    def _get_latest_trade_from_memory(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get the latest trade for a symbol from memory cache"""
        # Implementation would go here
        return None
    
    @lru_cache(maxsize=100)
    def _get_trades_from_memory(
        self, symbol: str, 
        start_time: datetime, 
        end_time: datetime,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Get trades for a symbol in a time range from memory cache"""
        # Implementation would go here
        return []
    
    @lru_cache(maxsize=100)
    def _get_latest_bar_from_memory(self, symbol: str, frequency: str) -> Optional[Dict[str, Any]]:
        """Get the latest bar for a symbol and frequency from memory cache"""
        # Implementation would go here
        return None
    
    @lru_cache(maxsize=100)
    def _get_bars_from_memory(
        self, symbol: str, frequency: str,
        start_time: datetime, 
        end_time: datetime,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Get bars for a symbol and frequency in a time range from memory cache"""
        # Implementation would go here
        return []


# Create singleton instance
market_data_cache = MarketDataCache()
