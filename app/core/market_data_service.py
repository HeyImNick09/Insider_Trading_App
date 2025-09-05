"""
Market data service for handling real-time market data
"""
import abc
import asyncio
import logging
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Tuple, Callable, Union

from fastapi import WebSocket
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session
from app.models.market_data import DataSourceType
from app.core.market_data_cache import market_data_cache


logger = logging.getLogger(__name__)


class MarketDataError(Exception):
    """Base exception for market data errors"""
    pass


class ConnectionError(MarketDataError):
    """Exception for connection errors"""
    pass


class SubscriptionError(MarketDataError):
    """Exception for subscription errors"""
    pass


class RateLimitError(MarketDataError):
    """Exception for rate limit errors"""
    pass


class BaseMarketDataProvider(abc.ABC):
    """Base class for market data providers"""
    
    def __init__(
        self,
        source_id: str,
        source_type: str,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None,
        websocket_url: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        self.source_id = source_id
        self.source_type = source_type
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.websocket_url = websocket_url
        self.config = config or {}
        
        self.is_connected = False
        self.active_subscriptions: Set[str] = set()
        self.websocket: Optional[WebSocket] = None
        self.ws_task: Optional[asyncio.Task] = None
        self.callbacks: Dict[str, List[Callable[[Dict[str, Any]], Awaitable[None]]]] = {
            "quote": [],
            "trade": [],
            "bar": [],
            "status": []
        }
    
    @abc.abstractmethod
    async def connect(self) -> bool:
        """Connect to the market data provider"""
        pass
    
    @abc.abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from the market data provider"""
        pass
    
    @abc.abstractmethod
    async def subscribe(self, symbol: str, data_type: str, frequency: Optional[str] = None) -> bool:
        """Subscribe to market data for a symbol"""
        pass
    
    @abc.abstractmethod
    async def unsubscribe(self, symbol: str, data_type: str, frequency: Optional[str] = None) -> bool:
        """Unsubscribe from market data for a symbol"""
        pass
    
    @abc.abstractmethod
    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get the latest quote for a symbol"""
        pass
    
    @abc.abstractmethod
    async def get_trades(self, symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent trades for a symbol"""
        pass
    
    @abc.abstractmethod
    async def get_bars(
        self, symbol: str, frequency: str,
        start: Optional[datetime] = None, end: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get historical bars for a symbol"""
        pass
    
    def add_callback(self, data_type: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]) -> None:
        """Add a callback for a data type"""
        if data_type in self.callbacks:
            self.callbacks[data_type].append(callback)
    
    def remove_callback(self, data_type: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]) -> None:
        """Remove a callback for a data type"""
        if data_type in self.callbacks and callback in self.callbacks[data_type]:
            self.callbacks[data_type].remove(callback)
    
    async def _handle_quote(self, quote_data: Dict[str, Any]) -> None:
        """Handle a quote update"""
        # Store in cache
        await market_data_cache.store_quote(quote_data)
        
        # Store in database
        async for session in get_async_session():
            from app.crud.crud_market_data import quote
            await quote.create(db=session, obj_in=quote_data)
        
        # Notify callbacks
        for callback in self.callbacks.get("quote", []):
            try:
                await callback(quote_data)
            except Exception as e:
                logger.error(f"Error in quote callback: {e}")
        
        # Broadcast to WebSocket clients
        await self._broadcast_to_clients("quote", quote_data)
    
    async def _handle_trade(self, trade_data: Dict[str, Any]) -> None:
        """Handle a trade update"""
        # Store in cache
        await market_data_cache.store_trade(trade_data)
        
        # Store in database
        async for session in get_async_session():
            from app.crud.crud_market_data import trade
            await trade.create(db=session, obj_in=trade_data)
        
        # Notify callbacks
        for callback in self.callbacks.get("trade", []):
            try:
                await callback(trade_data)
            except Exception as e:
                logger.error(f"Error in trade callback: {e}")
        
        # Broadcast to WebSocket clients
        await self._broadcast_to_clients("trade", trade_data)
    
    async def _handle_bar(self, bar_data: Dict[str, Any]) -> None:
        """Handle a bar update"""
        # Store in cache
        await market_data_cache.store_bar(bar_data)
        
        # Store in database
        async for session in get_async_session():
            from app.crud.crud_market_data import bar
            await bar.create(db=session, obj_in=bar_data)
        
        # Notify callbacks
        for callback in self.callbacks.get("bar", []):
            try:
                await callback(bar_data)
            except Exception as e:
                logger.error(f"Error in bar callback: {e}")
        
        # Broadcast to WebSocket clients
        await self._broadcast_to_clients("bar", bar_data)
    
    async def _handle_status(self, status_data: Dict[str, Any]) -> None:
        """Handle a status update"""
        # Store in database
        async for session in get_async_session():
            from app.crud.crud_market_data import market_data_source
            await market_data_source.update_status(db=session, source_id=status_data.get("source_id"), status=status_data.get("status"), error_message=status_data.get("error_message"))
        
        # Notify callbacks
        for callback in self.callbacks.get("status", []):
            try:
                await callback(status_data)
            except Exception as e:
                logger.error(f"Error in status callback: {e}")
        
        # Broadcast to WebSocket clients
        await self._broadcast_to_clients("status", status_data)
    
    async def _broadcast_to_clients(self, data_type: str, data: Dict[str, Any]) -> None:
        """Broadcast data to WebSocket clients"""
        # This method should be implemented by subclasses
        pass
    
    async def _websocket_listener(self) -> None:
        """Listen for WebSocket messages"""
        # This method should be implemented by subclasses
        pass


class MarketDataService:
    """Service for managing market data providers and subscriptions"""
    
    def __init__(self):
        self._providers: Dict[str, BaseMarketDataProvider] = {}
        self._provider_factories: Dict[str, Callable[..., BaseMarketDataProvider]] = {}
        self._active_sources: Dict[str, Dict[str, Any]] = {}
        self._client_subscriptions: Dict[str, Set[str]] = {}  # client_id -> set of subscription keys
        self._subscription_clients: Dict[str, Set[str]] = {}  # subscription key -> set of client_ids
        self._websocket_clients: Dict[str, WebSocket] = {}  # client_id -> websocket
        self.initialized = False
    
    def register_provider_factory(
        self, source_type: str, factory: Callable[..., BaseMarketDataProvider]
    ) -> None:
        """Register a factory function for a market data provider"""
        self._provider_factories[source_type] = factory
    
    async def initialize(self) -> None:
        """Initialize the market data service"""
        if self.initialized:
            return
        
        # Initialize cache
        await market_data_cache.initialize()
        
        # Load active market data sources from database
        async for session in get_async_session():
            from app.crud.crud_market_data import market_data_source
            sources = await market_data_source.get_active_sources(db=session)
            
            for source in sources:
                await self.add_provider(source)
                await self.connect_provider(source.id)
        
        self.initialized = True
        logger.info("Market data service initialized")
    
    async def add_provider(self, source: Dict[str, Any]) -> BaseMarketDataProvider:
        """Add a market data provider"""
        if source.id in self._providers:
            return self._providers[source.id]
        
        if source.source_type not in self._provider_factories:
            raise ValueError(f"Unknown market data source type: {source.source_type}")
        
        # Create provider
        provider = self._provider_factories[source.source_type](
            source_id=source.id,
            source_type=source.source_type,
            api_key=source.api_key,
            api_secret=source.api_secret,
            base_url=source.base_url,
            websocket_url=source.websocket_url,
            config=source.config
        )
        
        # Add provider
        self._providers[source.id] = provider
        self._active_sources[source.id] = source
        
        # Add callbacks
        provider.add_callback("quote", self._handle_quote)
        provider.add_callback("trade", self._handle_trade)
        provider.add_callback("bar", self._handle_bar)
        provider.add_callback("status", self._handle_status)
        
        return provider
    
    async def remove_provider(self, source_id: str) -> None:
        """Remove a market data provider"""
        if source_id in self._providers:
            provider = self._providers[source_id]
            
            # Disconnect provider
            if provider.is_connected:
                await provider.disconnect()
            
            # Remove provider
            del self._providers[source_id]
            
            if source_id in self._active_sources:
                del self._active_sources[source_id]
    
    async def connect_provider(self, source_id: str) -> bool:
        """Connect to a market data provider"""
        if source_id not in self._providers:
            return False
        
        provider = self._providers[source_id]
        
        try:
            result = await provider.connect()
            
            # Update source status
            async for session in get_async_session():
                from app.crud.crud_market_data import market_data_source
                await market_data_source.update_status(
                    db=session,
                    db_obj=self._active_sources[source_id],
                    status="active" if result else "error"
                )
            
            return result
        except Exception as e:
            logger.error(f"Error connecting to market data provider {source_id}: {e}")
            
            # Update source status
            async for session in get_async_session():
                from app.crud.crud_market_data import market_data_source
                await market_data_source.update_status(
                    db=session,
                    db_obj=self._active_sources[source_id],
                    status="error",
                    error_message=str(e)
                )
            
            return False
    
    async def disconnect_provider(self, source_id: str) -> bool:
        """Disconnect from a market data provider"""
        if source_id not in self._providers:
            return False
        
        provider = self._providers[source_id]
        
        try:
            result = await provider.disconnect()
            
            # Update source status
            async for session in get_async_session():
                from app.crud.crud_market_data import market_data_source
                await market_data_source.update_status(
                    db=session,
                    db_obj=self._active_sources[source_id],
                    status="inactive"
                )
            
            return result
        except Exception as e:
            logger.error(f"Error disconnecting from market data provider {source_id}: {e}")
            return False
    
    async def subscribe(
        self, source_id: str, symbol: str, data_type: str,
        frequency: Optional[str] = None, client_id: Optional[str] = None
    ) -> bool:
        """Subscribe to market data"""
        if source_id not in self._providers:
            return False
        
        provider = self._providers[source_id]
        
        # Create subscription key
        subscription_key = f"{source_id}:{symbol}:{data_type}"
        if frequency:
            subscription_key += f":{frequency}"
        
        # Add client subscription if client_id is provided
        if client_id:
            if client_id not in self._client_subscriptions:
                self._client_subscriptions[client_id] = set()
            self._client_subscriptions[client_id].add(subscription_key)
            
            if subscription_key not in self._subscription_clients:
                self._subscription_clients[subscription_key] = set()
            self._subscription_clients[subscription_key].add(client_id)
        
        try:
            return await provider.subscribe(symbol, data_type, frequency)
        except Exception as e:
            logger.error(f"Error subscribing to {symbol} {data_type} on {source_id}: {e}")
            return False
    
    async def unsubscribe(
        self, source_id: str, symbol: str, data_type: str,
        frequency: Optional[str] = None, client_id: Optional[str] = None
    ) -> bool:
        """Unsubscribe from market data"""
        if source_id not in self._providers:
            return False
        
        provider = self._providers[source_id]
        
        # Create subscription key
        subscription_key = f"{source_id}:{symbol}:{data_type}"
        if frequency:
            subscription_key += f":{frequency}"
        
        # Remove client subscription if client_id is provided
        if client_id and client_id in self._client_subscriptions:
            self._client_subscriptions[client_id].discard(subscription_key)
            
            if subscription_key in self._subscription_clients:
                self._subscription_clients[subscription_key].discard(client_id)
                
                # If no more clients are subscribed, unsubscribe from provider
                if not self._subscription_clients[subscription_key]:
                    try:
                        return await provider.unsubscribe(symbol, data_type, frequency)
                    except Exception as e:
                        logger.error(f"Error unsubscribing from {symbol} {data_type} on {source_id}: {e}")
                        return False
            
            return True
        
        # If no client_id is provided, unsubscribe from provider
        try:
            return await provider.unsubscribe(symbol, data_type, frequency)
        except Exception as e:
            logger.error(f"Error unsubscribing from {symbol} {data_type} on {source_id}: {e}")
            return False
    
    async def get_quote(self, source_id: str, symbol: str) -> Dict[str, Any]:
        """
        Get the latest quote for a symbol from a specific source
        
        Args:
            source_id: Market data source ID
            symbol: Symbol to get quote for
            
        Returns:
            Dict[str, Any]: Quote data
            
        Raises:
            ProviderNotFoundError: If the provider is not found
            ConnectionError: If the provider is not connected
        """
        # Try cache first
        cached_quote = await market_data_cache.get_latest_quote(symbol)
        if cached_quote and cached_quote.get('source_id') == source_id:
            return cached_quote
        
        # Fall back to provider
        provider = self._get_provider(source_id)
        
        if not provider.is_connected:
            raise ConnectionError(f"Provider {source_id} is not connected")
        
        return await provider.get_quote(symbol)
    
    async def get_trades(self, source_id: str, symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent trades for a symbol from a specific source
        
        Args:
            source_id: Market data source ID
            symbol: Symbol to get trades for
            limit: Maximum number of trades to return
            
        Returns:
            List[Dict[str, Any]]: List of trade data
            
        Raises:
            ProviderNotFoundError: If the provider is not found
            ConnectionError: If the provider is not connected
        """
        # Try cache first
        cached_trades = await market_data_cache.get_trades(symbol)
        if cached_trades and all(trade.get('source_id') == source_id for trade in cached_trades):
            return cached_trades[:limit]
        
        # Fall back to provider
        provider = self._get_provider(source_id)
        
        if not provider.is_connected:
            raise ConnectionError(f"Provider {source_id} is not connected")
        
        return await provider.get_trades(symbol, limit)
    
    async def get_bars(
        self, source_id: str, symbol: str, frequency: str,
        start: Optional[datetime] = None, end: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get historical bars for a symbol from a specific source
        
        Args:
            source_id: Market data source ID
            symbol: Symbol to get bars for
            frequency: Bar frequency (e.g., 1m, 5m, 1h, 1d)
            start: Start time for bars
            end: End time for bars
            limit: Maximum number of bars to return
            
        Returns:
            List[Dict[str, Any]]: List of bar data
            
        Raises:
            ProviderNotFoundError: If the provider is not found
            ConnectionError: If the provider is not connected
        """
        # Try cache first
        cached_bars = await market_data_cache.get_bars(symbol, frequency, start, end, limit)
        if cached_bars and all(bar.get('source_id') == source_id for bar in cached_bars):
            return cached_bars[:limit]
        
        # Fall back to provider
        provider = self._get_provider(source_id)
        
        if not provider.is_connected:
            raise ConnectionError(f"Provider {source_id} is not connected")
        
        return await provider.get_bars(symbol, frequency, start, end, limit)
    
    async def register_websocket(self, client_id: str, websocket: WebSocket) -> None:
        """Register a WebSocket client"""
        self._websocket_clients[client_id] = websocket
    
    async def unregister_websocket(self, client_id: str) -> None:
        """Unregister a WebSocket client"""
        if client_id in self._websocket_clients:
            del self._websocket_clients[client_id]
        
        # Unsubscribe from all subscriptions
        if client_id in self._client_subscriptions:
            subscriptions = list(self._client_subscriptions[client_id])
            for subscription_key in subscriptions:
                parts = subscription_key.split(":")
                source_id = parts[0]
                symbol = parts[1]
                data_type = parts[2]
                frequency = parts[3] if len(parts) > 3 else None
                
                await self.unsubscribe(source_id, symbol, data_type, frequency, client_id)
            
            del self._client_subscriptions[client_id]
    
    async def _handle_quote(self, data: Dict[str, Any]) -> None:
        """Handle a quote update"""
        source_id = data.get("source_id")
        symbol = data.get("symbol")
        
        if not source_id or not symbol:
            return
        
        # Store quote in database
        async for db in get_db():
            await quote.create_quote(
                db=db,
                symbol=symbol,
                bid_price=data.get("bid_price", 0.0),
                ask_price=data.get("ask_price", 0.0),
                bid_size=data.get("bid_size", 0),
                ask_size=data.get("ask_size", 0),
                timestamp=data.get("timestamp", datetime.utcnow()),
                source=source_id,
                source_timestamp=data.get("source_timestamp")
            )
        
        # Send quote to subscribed clients
        subscription_key = f"{source_id}:{symbol}:quote"
        await self._send_to_clients(subscription_key, {
            "type": "quote",
            "data": data
        })
    
    async def _handle_trade(self, data: Dict[str, Any]) -> None:
        """Handle a trade update"""
        source_id = data.get("source_id")
        symbol = data.get("symbol")
        
        if not source_id or not symbol:
            return
        
        # Store trade in database
        async for db in get_db():
            await trade.create_trade(
                db=db,
                symbol=symbol,
                price=data.get("price", 0.0),
                size=data.get("size", 0),
                exchange=data.get("exchange"),
                timestamp=data.get("timestamp", datetime.utcnow()),
                source=source_id,
                source_timestamp=data.get("source_timestamp")
            )
        
        # Send trade to subscribed clients
        subscription_key = f"{source_id}:{symbol}:trade"
        await self._send_to_clients(subscription_key, {
            "type": "trade",
            "data": data
        })
    
    async def _handle_bar(self, data: Dict[str, Any]) -> None:
        """Handle a bar update"""
        source_id = data.get("source_id")
        symbol = data.get("symbol")
        frequency = data.get("frequency")
        
        if not source_id or not symbol or not frequency:
            return
        
        # Store bar in database
        async for db in get_db():
            await bar.create_bar(
                db=db,
                symbol=symbol,
                open=data.get("open", 0.0),
                high=data.get("high", 0.0),
                low=data.get("low", 0.0),
                close=data.get("close", 0.0),
                volume=data.get("volume", 0),
                timestamp=data.get("timestamp", datetime.utcnow()),
                frequency=frequency,
                source=source_id,
                source_timestamp=data.get("source_timestamp")
            )
        
        # Send bar to subscribed clients
        subscription_key = f"{source_id}:{symbol}:bar:{frequency}"
        await self._send_to_clients(subscription_key, {
            "type": "bar",
            "data": data
        })
    
    async def _handle_status(self, data: Dict[str, Any]) -> None:
        """Handle a status update"""
        source_id = data.get("source_id")
        status = data.get("status")
        
        if not source_id or not status:
            return
        
        # Update source status in database
        async for db in get_db():
            if source_id in self._active_sources:
                await market_data_source.update_status(
                    db=db,
                    db_obj=self._active_sources[source_id],
                    status=status,
                    error_message=data.get("error_message")
                )
    
    async def _send_to_clients(self, subscription_key: str, message: Dict[str, Any]) -> None:
        """Send a message to subscribed clients"""
        if subscription_key not in self._subscription_clients:
            return
        
        for client_id in self._subscription_clients[subscription_key]:
            if client_id in self._websocket_clients:
                try:
                    await self._websocket_clients[client_id].send_json(message)
                except Exception as e:
                    logger.error(f"Error sending message to client {client_id}: {e}")
                    await self.unregister_websocket(client_id)


# Create singleton instance
market_data_service = MarketDataService()
