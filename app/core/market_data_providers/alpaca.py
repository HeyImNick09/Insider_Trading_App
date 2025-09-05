"""
Alpaca market data provider implementation
"""
import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set, Tuple

import aiohttp
import websockets
from dateutil import parser

from app.core.market_data_service import (
    BaseMarketDataProvider, ConnectionError, SubscriptionError, RateLimitError
)


logger = logging.getLogger(__name__)


class AlpacaMarketDataProvider(BaseMarketDataProvider):
    """Alpaca market data provider implementation"""
    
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
        super().__init__(
            source_id=source_id,
            source_type=source_type,
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url or "https://data.alpaca.markets/v2",
            websocket_url=websocket_url or "wss://stream.data.alpaca.markets/v2/iex",
            config=config
        )
        
        self.session: Optional[aiohttp.ClientSession] = None
        self.ws_conn: Optional[websockets.WebSocketClientProtocol] = None
        self.authenticated = False
        self.subscriptions: Dict[str, Set[str]] = {
            "trades": set(),
            "quotes": set(),
            "bars": set()
        }
        self.subscription_mapping: Dict[str, Tuple[str, Optional[str]]] = {}
    
    async def connect(self) -> bool:
        """Connect to Alpaca market data API"""
        if not self.api_key or not self.api_secret:
            raise ConnectionError("API key and secret are required for Alpaca market data")
        
        # Create HTTP session
        if not self.session:
            self.session = aiohttp.ClientSession(
                headers={
                    "APCA-API-KEY-ID": self.api_key,
                    "APCA-API-SECRET-KEY": self.api_secret
                }
            )
        
        # Test connection with a simple API call
        try:
            async with self.session.get(f"{self.base_url}/stocks/AAPL/trades/latest") as response:
                if response.status == 403:
                    raise ConnectionError("Invalid API credentials")
                elif response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to connect to Alpaca API: {response.status}")
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Alpaca API: {e}")
        
        # Connect to WebSocket
        try:
            self.ws_conn = await websockets.connect(self.websocket_url)
            
            # Authenticate
            auth_msg = {
                "action": "auth",
                "key": self.api_key,
                "secret": self.api_secret
            }
            await self.ws_conn.send(json.dumps(auth_msg))
            
            # Wait for authentication response
            response = await self.ws_conn.recv()
            response_data = json.loads(response)
            
            if response_data[0]["T"] != "success" or response_data[0]["msg"] != "authenticated":
                raise ConnectionError(f"Failed to authenticate with Alpaca WebSocket: {response_data}")
            
            self.authenticated = True
            self.is_connected = True
            
            # Start WebSocket listener
            self.ws_task = asyncio.create_task(self._websocket_listener())
            
            # Notify status
            await self._notify_callbacks("status", {
                "source_id": self.source_id,
                "status": "active",
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return True
        except (websockets.WebSocketException, ConnectionError) as e:
            logger.error(f"Failed to connect to Alpaca WebSocket: {e}")
            self.authenticated = False
            self.is_connected = False
            
            # Notify status
            await self._notify_callbacks("status", {
                "source_id": self.source_id,
                "status": "error",
                "error_message": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return False
    
    async def disconnect(self) -> bool:
        """Disconnect from Alpaca market data API"""
        # Cancel WebSocket listener task
        if self.ws_task and not self.ws_task.done():
            self.ws_task.cancel()
            try:
                await self.ws_task
            except asyncio.CancelledError:
                pass
        
        # Close WebSocket connection
        if self.ws_conn:
            try:
                await self.ws_conn.close()
            except Exception as e:
                logger.error(f"Error closing WebSocket connection: {e}")
            self.ws_conn = None
        
        # Close HTTP session
        if self.session:
            try:
                await self.session.close()
            except Exception as e:
                logger.error(f"Error closing HTTP session: {e}")
            self.session = None
        
        self.authenticated = False
        self.is_connected = False
        
        # Clear subscriptions
        self.subscriptions = {
            "trades": set(),
            "quotes": set(),
            "bars": set()
        }
        self.subscription_mapping = {}
        
        # Notify status
        await self._notify_callbacks("status", {
            "source_id": self.source_id,
            "status": "inactive",
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return True
    
    async def subscribe(self, symbol: str, data_type: str, frequency: Optional[str] = None) -> bool:
        """Subscribe to market data for a symbol"""
        if not self.is_connected or not self.authenticated or not self.ws_conn:
            raise ConnectionError("Not connected to Alpaca WebSocket")
        
        # Map data type to Alpaca subscription type
        alpaca_type = self._map_data_type(data_type, frequency)
        if not alpaca_type:
            raise SubscriptionError(f"Unsupported data type: {data_type}")
        
        # Add to subscriptions
        self.subscriptions[alpaca_type].add(symbol)
        
        # Store subscription mapping
        sub_key = self._get_subscription_key(symbol, data_type, frequency)
        self.subscription_mapping[sub_key] = (alpaca_type, symbol)
        
        # Send subscription message
        sub_msg = {
            "action": "subscribe",
            alpaca_type: [symbol]
        }
        await self.ws_conn.send(json.dumps(sub_msg))
        
        return True
    
    async def unsubscribe(self, symbol: str, data_type: str, frequency: Optional[str] = None) -> bool:
        """Unsubscribe from market data for a symbol"""
        if not self.is_connected or not self.authenticated or not self.ws_conn:
            return False
        
        # Map data type to Alpaca subscription type
        alpaca_type = self._map_data_type(data_type, frequency)
        if not alpaca_type:
            return False
        
        # Remove from subscriptions
        if symbol in self.subscriptions[alpaca_type]:
            self.subscriptions[alpaca_type].remove(symbol)
        
        # Remove subscription mapping
        sub_key = self._get_subscription_key(symbol, data_type, frequency)
        if sub_key in self.subscription_mapping:
            del self.subscription_mapping[sub_key]
        
        # Send unsubscription message
        unsub_msg = {
            "action": "unsubscribe",
            alpaca_type: [symbol]
        }
        await self.ws_conn.send(json.dumps(unsub_msg))
        
        return True
    
    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get the latest quote for a symbol"""
        if not self.session:
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.get(f"{self.base_url}/stocks/{symbol}/quotes/latest") as response:
                if response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to get quote: {response.status}")
                
                data = await response.json()
                quote = data["quote"]
                
                return {
                    "symbol": symbol,
                    "bid_price": quote["bp"],
                    "ask_price": quote["ap"],
                    "bid_size": quote["bs"],
                    "ask_size": quote["as"],
                    "timestamp": parser.parse(quote["t"]),
                    "source_id": self.source_id,
                    "source_timestamp": parser.parse(quote["t"])
                }
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get quote: {e}")
    
    async def get_trades(self, symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent trades for a symbol"""
        if not self.session:
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.get(
                f"{self.base_url}/stocks/{symbol}/trades",
                params={"limit": limit}
            ) as response:
                if response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to get trades: {response.status}")
                
                data = await response.json()
                trades = data["trades"]
                
                return [
                    {
                        "symbol": symbol,
                        "price": trade["p"],
                        "size": trade["s"],
                        "exchange": trade["x"],
                        "timestamp": parser.parse(trade["t"]),
                        "source_id": self.source_id,
                        "source_timestamp": parser.parse(trade["t"])
                    }
                    for trade in trades
                ]
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get trades: {e}")
    
    async def get_bars(
        self, symbol: str, frequency: str,
        start: Optional[datetime] = None, end: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get historical bars for a symbol"""
        if not self.session:
            raise ConnectionError("Not connected to Alpaca API")
        
        # Map frequency to Alpaca timeframe
        timeframe = self._map_frequency(frequency)
        if not timeframe:
            raise SubscriptionError(f"Unsupported frequency: {frequency}")
        
        # Set default start/end times
        if not end:
            end = datetime.utcnow()
        if not start:
            start = end - timedelta(days=7)
        
        params = {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "limit": limit,
            "timeframe": timeframe
        }
        
        try:
            async with self.session.get(
                f"{self.base_url}/stocks/{symbol}/bars",
                params=params
            ) as response:
                if response.status == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to get bars: {response.status}")
                
                data = await response.json()
                bars = data["bars"]
                
                return [
                    {
                        "symbol": symbol,
                        "open": bar["o"],
                        "high": bar["h"],
                        "low": bar["l"],
                        "close": bar["c"],
                        "volume": bar["v"],
                        "timestamp": parser.parse(bar["t"]),
                        "frequency": frequency,
                        "source_id": self.source_id,
                        "source_timestamp": parser.parse(bar["t"])
                    }
                    for bar in bars
                ]
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get bars: {e}")
    
    async def _websocket_listener(self) -> None:
        """Listen for websocket messages"""
        if not self.ws_conn:
            return
        
        try:
            while True:
                message = await self.ws_conn.recv()
                data = json.loads(message)
                
                for item in data:
                    await self._handle_websocket_message(item)
        except websockets.ConnectionClosed:
            logger.info("Alpaca WebSocket connection closed")
            self.is_connected = False
            
            # Notify status
            await self._notify_callbacks("status", {
                "source_id": self.source_id,
                "status": "error",
                "error_message": "WebSocket connection closed",
                "timestamp": datetime.utcnow().isoformat()
            })
        except Exception as e:
            logger.error(f"Error in Alpaca WebSocket listener: {e}")
            self.is_connected = False
            
            # Notify status
            await self._notify_callbacks("status", {
                "source_id": self.source_id,
                "status": "error",
                "error_message": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
    
    async def _handle_websocket_message(self, message: Dict[str, Any]) -> None:
        """Handle a websocket message"""
        msg_type = message.get("T")
        
        if msg_type == "q":  # Quote
            symbol = message.get("S")
            
            quote_data = {
                "symbol": symbol,
                "bid_price": message.get("bp", 0.0),
                "ask_price": message.get("ap", 0.0),
                "bid_size": message.get("bs", 0),
                "ask_size": message.get("as", 0),
                "timestamp": datetime.utcnow(),
                "source_id": self.source_id,
                "source_timestamp": parser.parse(message.get("t")) if message.get("t") else None
            }
            
            await self._notify_callbacks("quote", quote_data)
        
        elif msg_type == "t":  # Trade
            symbol = message.get("S")
            
            trade_data = {
                "symbol": symbol,
                "price": message.get("p", 0.0),
                "size": message.get("s", 0),
                "exchange": message.get("x"),
                "timestamp": datetime.utcnow(),
                "source_id": self.source_id,
                "source_timestamp": parser.parse(message.get("t")) if message.get("t") else None
            }
            
            await self._notify_callbacks("trade", trade_data)
        
        elif msg_type == "b":  # Bar
            symbol = message.get("S")
            
            bar_data = {
                "symbol": symbol,
                "open": message.get("o", 0.0),
                "high": message.get("h", 0.0),
                "low": message.get("l", 0.0),
                "close": message.get("c", 0.0),
                "volume": message.get("v", 0),
                "timestamp": datetime.utcnow(),
                "frequency": self._reverse_map_frequency(message.get("tf", "1Min")),
                "source_id": self.source_id,
                "source_timestamp": parser.parse(message.get("t")) if message.get("t") else None
            }
            
            await self._notify_callbacks("bar", bar_data)
        
        elif msg_type == "error":
            logger.error(f"Alpaca WebSocket error: {message.get('msg')}")
            
            # Notify status
            await self._notify_callbacks("status", {
                "source_id": self.source_id,
                "status": "error",
                "error_message": message.get("msg"),
                "timestamp": datetime.utcnow().isoformat()
            })
    
    def _map_data_type(self, data_type: str, frequency: Optional[str] = None) -> Optional[str]:
        """Map data type to Alpaca subscription type"""
        if data_type == "quote":
            return "quotes"
        elif data_type == "trade":
            return "trades"
        elif data_type == "bar" and frequency:
            return "bars"
        return None
    
    def _map_frequency(self, frequency: str) -> Optional[str]:
        """Map frequency to Alpaca timeframe"""
        frequency_map = {
            "1m": "1Min",
            "5m": "5Min",
            "15m": "15Min",
            "1h": "1Hour",
            "1d": "1Day"
        }
        return frequency_map.get(frequency)
    
    def _reverse_map_frequency(self, alpaca_timeframe: str) -> str:
        """Map Alpaca timeframe to frequency"""
        reverse_map = {
            "1Min": "1m",
            "5Min": "5m",
            "15Min": "15m",
            "1Hour": "1h",
            "1Day": "1d"
        }
        return reverse_map.get(alpaca_timeframe, "1m")


def create_alpaca_provider(
    source_id: str,
    source_type: str,
    api_key: Optional[str] = None,
    api_secret: Optional[str] = None,
    base_url: Optional[str] = None,
    websocket_url: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None
) -> AlpacaMarketDataProvider:
    """Create an Alpaca market data provider"""
    return AlpacaMarketDataProvider(
        source_id=source_id,
        source_type=source_type,
        api_key=api_key,
        api_secret=api_secret,
        base_url=base_url,
        websocket_url=websocket_url,
        config=config
    )
