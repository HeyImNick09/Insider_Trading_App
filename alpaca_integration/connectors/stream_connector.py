"""
StreamConnector class for real-time market data streaming.
"""
import json
import logging
import threading
import asyncio
import queue
from typing import Dict, List, Any, Optional, Set, Callable

import websockets
from websockets.exceptions import ConnectionClosed

from ..config import settings

logger = logging.getLogger(__name__)

class StreamConnector:
    """
    Connector for Alpaca streaming API to receive real-time market data.
    Handles WebSocket connections for trade updates, quotes, and bars.
    """
    
    def __init__(self, api_key: str = None, api_secret: str = None, paper_trading: bool = True):
        """
        Initialize stream connector
        
        Args:
            api_key: Alpaca API key (defaults to environment variable)
            api_secret: Alpaca API secret (defaults to environment variable)
            paper_trading: Whether to use paper trading API
        """
        # API credentials
        self.api_key = api_key or settings.ALPACA_API_KEY
        self.api_secret = api_secret or settings.ALPACA_API_SECRET
        
        if not self.api_key or not self.api_secret:
            raise ValueError("Alpaca API credentials not provided. Set ALPACA_API_KEY and ALPACA_API_SECRET environment variables.")
        
        # Set API endpoint based on paper trading flag
        self.paper_trading = paper_trading
        self.base_url = "wss://paper-api.alpaca.markets/stream" if paper_trading else "wss://api.alpaca.markets/stream"
        self.data_stream_url = "wss://data.alpaca.markets/stream"
        
        # Connection state
        self.conn = None
        self.data_conn = None
        self.running = False
        self.authenticated = False
        self.data_authenticated = False
        
        # Subscriptions
        self.trade_updates_subscribed = False
        self.subscribed_quotes = set()
        self.subscribed_trades = set()
        self.subscribed_bars = set()
        
        # Message handlers
        self.trade_update_handlers = []
        self.quote_handlers = []
        self.trade_handlers = []
        self.bar_handlers = []
        self.status_handlers = []
        
        # Message queue for async processing
        self.message_queue = queue.Queue()
        self.processor_thread = None
    
    async def connect(self):
        """Connect to Alpaca streaming API"""
        logger.info("Connecting to Alpaca streaming API...")
        
        # Connect to account updates stream
        try:
            self.conn = await websockets.connect(self.base_url)
            await self._authenticate()
            logger.info("Connected to Alpaca account stream")
        except Exception as e:
            logger.error(f"Error connecting to Alpaca account stream: {e}")
            raise
        
        # Connect to market data stream
        try:
            self.data_conn = await websockets.connect(self.data_stream_url)
            await self._authenticate_data()
            logger.info("Connected to Alpaca market data stream")
        except Exception as e:
            logger.error(f"Error connecting to Alpaca market data stream: {e}")
            raise
    
    async def _authenticate(self):
        """Authenticate with Alpaca streaming API"""
        auth_msg = {
            "action": "authenticate",
            "data": {
                "key_id": self.api_key,
                "secret_key": self.api_secret
            }
        }
        
        await self.conn.send(json.dumps(auth_msg))
        response = await self.conn.recv()
        response_data = json.loads(response)
        
        if response_data.get('data', {}).get('status') != 'authorized':
            raise ValueError(f"Authentication failed: {response_data}")
        
        self.authenticated = True
        logger.info("Authenticated with Alpaca account stream")
    
    async def _authenticate_data(self):
        """Authenticate with Alpaca market data streaming API"""
        auth_msg = {
            "action": "authenticate",
            "data": {
                "key_id": self.api_key,
                "secret_key": self.api_secret
            }
        }
        
        await self.data_conn.send(json.dumps(auth_msg))
        response = await self.data_conn.recv()
        response_data = json.loads(response)
        
        if response_data.get('data', {}).get('status') != 'authorized':
            raise ValueError(f"Data stream authentication failed: {response_data}")
        
        self.data_authenticated = True
        logger.info("Authenticated with Alpaca market data stream")
    
    async def subscribe_trade_updates(self):
        """Subscribe to trade updates"""
        if not self.authenticated:
            raise ValueError("Not authenticated with Alpaca account stream")
        
        sub_msg = {
            "action": "listen",
            "data": {
                "streams": ["trade_updates"]
            }
        }
        
        await self.conn.send(json.dumps(sub_msg))
        self.trade_updates_subscribed = True
        logger.info("Subscribed to trade updates")
    
    async def subscribe_quotes(self, symbols: List[str]):
        """
        Subscribe to real-time quotes
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Add to subscribed symbols
        self.subscribed_quotes.update(formatted_symbols)
        
        # Create subscription message
        sub_msg = {
            "action": "subscribe",
            "data": {
                "streams": [f"Q.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(sub_msg))
        logger.info(f"Subscribed to quotes for {len(formatted_symbols)} symbols")
    
    async def subscribe_trades(self, symbols: List[str]):
        """
        Subscribe to real-time trades
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Add to subscribed symbols
        self.subscribed_trades.update(formatted_symbols)
        
        # Create subscription message
        sub_msg = {
            "action": "subscribe",
            "data": {
                "streams": [f"T.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(sub_msg))
        logger.info(f"Subscribed to trades for {len(formatted_symbols)} symbols")
    
    async def subscribe_bars(self, symbols: List[str]):
        """
        Subscribe to real-time minute bars
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Add to subscribed symbols
        self.subscribed_bars.update(formatted_symbols)
        
        # Create subscription message
        sub_msg = {
            "action": "subscribe",
            "data": {
                "streams": [f"AM.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(sub_msg))
        logger.info(f"Subscribed to minute bars for {len(formatted_symbols)} symbols")
    
    async def unsubscribe_quotes(self, symbols: List[str]):
        """
        Unsubscribe from real-time quotes
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Remove from subscribed symbols
        self.subscribed_quotes.difference_update(formatted_symbols)
        
        # Create unsubscription message
        unsub_msg = {
            "action": "unsubscribe",
            "data": {
                "streams": [f"Q.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(unsub_msg))
        logger.info(f"Unsubscribed from quotes for {len(formatted_symbols)} symbols")
    
    async def unsubscribe_trades(self, symbols: List[str]):
        """
        Unsubscribe from real-time trades
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Remove from subscribed symbols
        self.subscribed_trades.difference_update(formatted_symbols)
        
        # Create unsubscription message
        unsub_msg = {
            "action": "unsubscribe",
            "data": {
                "streams": [f"T.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(unsub_msg))
        logger.info(f"Unsubscribed from trades for {len(formatted_symbols)} symbols")
    
    async def unsubscribe_bars(self, symbols: List[str]):
        """
        Unsubscribe from real-time minute bars
        
        Args:
            symbols: List of stock symbols
        """
        if not self.data_authenticated:
            raise ValueError("Not authenticated with Alpaca market data stream")
        
        # Format symbols
        formatted_symbols = [s.upper() for s in symbols]
        
        # Remove from subscribed symbols
        self.subscribed_bars.difference_update(formatted_symbols)
        
        # Create unsubscription message
        unsub_msg = {
            "action": "unsubscribe",
            "data": {
                "streams": [f"AM.{symbol}" for symbol in formatted_symbols]
            }
        }
        
        await self.data_conn.send(json.dumps(unsub_msg))
        logger.info(f"Unsubscribed from minute bars for {len(formatted_symbols)} symbols")
    
    def add_trade_update_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Add trade update handler
        
        Args:
            handler: Function to handle trade updates
        """
        self.trade_update_handlers.append(handler)
    
    def add_quote_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Add quote handler
        
        Args:
            handler: Function to handle quotes
        """
        self.quote_handlers.append(handler)
    
    def add_trade_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Add trade handler
        
        Args:
            handler: Function to handle trades
        """
        self.trade_handlers.append(handler)
    
    def add_bar_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Add bar handler
        
        Args:
            handler: Function to handle minute bars
        """
        self.bar_handlers.append(handler)
    
    def add_status_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Add status handler
        
        Args:
            handler: Function to handle status updates
        """
        self.status_handlers.append(handler)
    
    def _process_message_queue(self):
        """Process messages from the queue"""
        while self.running:
            try:
                message = self.message_queue.get(timeout=1.0)
                self._handle_message(message)
                self.message_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    def _handle_message(self, message: Dict[str, Any]):
        """
        Handle incoming message
        
        Args:
            message: Message to handle
        """
        try:
            stream = message.get('stream')
            
            if stream == 'trade_updates':
                # Handle trade updates
                for handler in self.trade_update_handlers:
                    handler(message.get('data'))
            elif stream and stream.startswith('Q.'):
                # Handle quotes
                for handler in self.quote_handlers:
                    handler(message.get('data'))
            elif stream and stream.startswith('T.'):
                # Handle trades
                for handler in self.trade_handlers:
                    handler(message.get('data'))
            elif stream and stream.startswith('AM.'):
                # Handle minute bars
                for handler in self.bar_handlers:
                    handler(message.get('data'))
            elif message.get('data', {}).get('status'):
                # Handle status updates
                for handler in self.status_handlers:
                    handler(message.get('data'))
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    async def _listen_for_messages(self):
        """Listen for messages from Alpaca streaming API"""
        try:
            # Listen for account updates
            account_task = asyncio.create_task(self._listen_account_stream())
            
            # Listen for market data
            data_task = asyncio.create_task(self._listen_data_stream())
            
            # Wait for both tasks to complete
            await asyncio.gather(account_task, data_task)
        except Exception as e:
            logger.error(f"Error in message listener: {e}")
            self.running = False
    
    async def _listen_account_stream(self):
        """Listen for messages from account stream"""
        while self.running:
            try:
                message = await self.conn.recv()
                data = json.loads(message)
                self.message_queue.put(data)
            except ConnectionClosed:
                logger.warning("Account stream connection closed")
                await self._reconnect_account_stream()
            except Exception as e:
                logger.error(f"Error receiving account stream message: {e}")
                await asyncio.sleep(1)
    
    async def _listen_data_stream(self):
        """Listen for messages from market data stream"""
        while self.running:
            try:
                message = await self.data_conn.recv()
                data = json.loads(message)
                self.message_queue.put(data)
            except ConnectionClosed:
                logger.warning("Data stream connection closed")
                await self._reconnect_data_stream()
            except Exception as e:
                logger.error(f"Error receiving data stream message: {e}")
                await asyncio.sleep(1)
    
    async def _reconnect_account_stream(self):
        """Reconnect to account stream"""
        try:
            logger.info("Reconnecting to account stream...")
            self.conn = await websockets.connect(self.base_url)
            await self._authenticate()
            
            # Resubscribe to trade updates if needed
            if self.trade_updates_subscribed:
                await self.subscribe_trade_updates()
                
            logger.info("Reconnected to account stream")
        except Exception as e:
            logger.error(f"Error reconnecting to account stream: {e}")
            await asyncio.sleep(5)
    
    async def _reconnect_data_stream(self):
        """Reconnect to market data stream"""
        try:
            logger.info("Reconnecting to market data stream...")
            self.data_conn = await websockets.connect(self.data_stream_url)
            await self._authenticate_data()
            
            # Resubscribe to quotes
            if self.subscribed_quotes:
                await self.subscribe_quotes(list(self.subscribed_quotes))
            
            # Resubscribe to trades
            if self.subscribed_trades:
                await self.subscribe_trades(list(self.subscribed_trades))
            
            # Resubscribe to bars
            if self.subscribed_bars:
                await self.subscribe_bars(list(self.subscribed_bars))
                
            logger.info("Reconnected to market data stream")
        except Exception as e:
            logger.error(f"Error reconnecting to market data stream: {e}")
            await asyncio.sleep(5)
    
    def start(self):
        """Start streaming"""
        if self.running:
            logger.warning("Stream connector already running")
            return
        
        self.running = True
        
        # Start message processor thread
        self.processor_thread = threading.Thread(target=self._process_message_queue)
        self.processor_thread.daemon = True
        self.processor_thread.start()
        
        # Start event loop for WebSocket connections
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # Connect and listen for messages
            loop.run_until_complete(self.connect())
            loop.run_until_complete(self._listen_for_messages())
        except KeyboardInterrupt:
            logger.info("Stream connector stopped by user")
        except Exception as e:
            logger.error(f"Error in stream connector: {e}")
        finally:
            self.running = False
            loop.close()
    
    def stop(self):
        """Stop streaming"""
        self.running = False
        
        # Wait for processor thread to finish
        if self.processor_thread:
            self.processor_thread.join(timeout=5.0)
        
        logger.info("Stream connector stopped")
    
    def start_async(self):
        """Start streaming in a separate thread"""
        thread = threading.Thread(target=self.start)
        thread.daemon = True
        thread.start()
        return thread
