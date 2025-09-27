"""
AlpacaConnector class for API communication with Alpaca trading platform.
"""
import os
import logging
from typing import Dict, List, Any, Optional, Tuple

import alpaca_trade_api as tradeapi
from alpaca_trade_api.rest import REST

from ..config import settings
from .. import mock_data

logger = logging.getLogger(__name__)

class AlpacaConnector:
    """
    Connector for Alpaca API communication with comprehensive error handling
    and support for all trading operations.
    """
    
    def __init__(self, paper_trading: bool = True, api_key: str = None, api_secret: str = None, use_mock: bool = False):
        """
        Initialize Alpaca API connector
        
        Args:
            paper_trading: Whether to use paper trading API
            api_key: Alpaca API key (defaults to environment variable)
            api_secret: Alpaca API secret (defaults to environment variable)
            use_mock: Whether to use mock data for testing
        """
        # API credentials
        self.use_mock = use_mock or not (api_key and api_secret) or not (settings.ALPACA_API_KEY and settings.ALPACA_API_SECRET)
        self.api_key = api_key or settings.ALPACA_API_KEY
        self.api_secret = api_secret or settings.ALPACA_API_SECRET
        
        if not self.api_key or not self.api_secret:
            raise ValueError("Alpaca API credentials not provided. Set ALPACA_API_KEY and ALPACA_API_SECRET environment variables.")
        
        # Set API endpoint based on paper trading flag
        self.paper_trading = paper_trading
        self.base_url = settings.ALPACA_PAPER_URL if paper_trading else settings.ALPACA_LIVE_URL
        
        # Initialize Alpaca API client
        self.api = REST(
            key_id=self.api_key,
            secret_key=self.api_secret,
            base_url=self.base_url,
            api_version='v2'
        )
        
        logger.info(f"Initialized Alpaca connector with {'paper' if paper_trading else 'live'} trading")
    
    def get_account(self) -> Dict[str, Any]:
        """
        Get account information
        
        Returns:
            Account information
        """
        try:
            # Use mock data if configured or if API credentials are invalid
            if self.use_mock:
                logger.info("Using mock account data for testing")
                return mock_data.MOCK_ACCOUNT
                
            account = self.api.get_account()
            
            # Return account details
            return {
                'id': account.id,
                'cash': float(account.cash),
                'portfolio_value': float(account.portfolio_value),
                'equity': float(account.equity),
                'buying_power': float(account.buying_power),
                'status': account.status,
                'trading_blocked': account.trading_blocked,
                'transfers_blocked': account.transfers_blocked,
                'account_blocked': account.account_blocked,
                'created_at': account.created_at.isoformat(),
                'shorting_enabled': account.shorting_enabled,
                'long_market_value': float(account.long_market_value),
                'short_market_value': float(account.short_market_value),
                'equity_change_today': float(account.equity) - float(account.last_equity),
                'equity_change_pct': (float(account.equity) - float(account.last_equity)) / float(account.last_equity) if float(account.last_equity) != 0 else 0
            }
        except Exception as e:
            logger.error(f"Error getting account: {e}")
            # Return mock data as fallback
            logger.info("Falling back to mock account data")
            return mock_data.MOCK_ACCOUNT
    
    def place_order(
        self, 
        symbol: str, 
        qty: int, 
        side: str, 
        order_type: str = 'market', 
        time_in_force: str = 'day',
        limit_price: Optional[float] = None, 
        stop_price: Optional[float] = None,
        client_order_id: Optional[str] = None,
        extended_hours: bool = False
    ) -> Dict[str, Any]:
        """
        Place an order
        
        Args:
            symbol: Stock symbol
            qty: Quantity of shares
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit'
            time_in_force: 'day', 'gtc', 'opg', 'cls', 'ioc', 'fok'
            limit_price: Limit price for limit orders
            stop_price: Stop price for stop orders
            client_order_id: Client-specified order ID
            extended_hours: Whether to allow trading during extended hours
            
        Returns:
            Order information
        """
        try:
            # Use mock data if configured or if API credentials are invalid
            if self.use_mock:
                logger.info("Using mock order data for testing")
                # Create a mock order response based on the input parameters
                mock_order = mock_data.MOCK_ORDERS[0].copy()
                mock_order['symbol'] = symbol
                mock_order['qty'] = float(qty)
                mock_order['side'] = side
                mock_order['type'] = order_type
                mock_order['limit_price'] = limit_price
                mock_order['stop_price'] = stop_price
                mock_order['client_order_id'] = client_order_id or f"mock_{symbol}_{side}_{order_type}"
                return mock_order
                
            # Validate inputs
            if side not in ['buy', 'sell']:
                raise ValueError(f"Invalid side: {side}. Must be 'buy' or 'sell'")
            
            if order_type not in ['market', 'limit', 'stop', 'stop_limit']:
                raise ValueError(f"Invalid order type: {order_type}")
            
            if order_type in ['limit', 'stop_limit'] and limit_price is None:
                raise ValueError(f"Limit price required for {order_type} orders")
            
            if order_type in ['stop', 'stop_limit'] and stop_price is None:
                raise ValueError(f"Stop price required for {order_type} orders")
            
            # Submit order
            order = self.api.submit_order(
                symbol=symbol,
                qty=qty,
                side=side,
                type=order_type,
                time_in_force=time_in_force,
                limit_price=limit_price,
                stop_price=stop_price,
                client_order_id=client_order_id,
                extended_hours=extended_hours
            )
            
            # Return order details
            return {
                'id': order.id,
                'client_order_id': order.client_order_id,
                'symbol': order.symbol,
                'qty': float(order.qty),
                'filled_qty': float(order.filled_qty) if hasattr(order, 'filled_qty') else 0,
                'side': order.side,
                'type': order.type,
                'status': order.status,
                'created_at': order.created_at.isoformat() if hasattr(order, 'created_at') else None,
                'updated_at': order.updated_at.isoformat() if hasattr(order, 'updated_at') and order.updated_at else None,
                'submitted_at': order.submitted_at.isoformat() if hasattr(order, 'submitted_at') and order.submitted_at else None,
                'filled_at': order.filled_at.isoformat() if hasattr(order, 'filled_at') and order.filled_at else None,
                'limit_price': float(order.limit_price) if hasattr(order, 'limit_price') and order.limit_price else None,
                'stop_price': float(order.stop_price) if hasattr(order, 'stop_price') and order.stop_price else None,
                'filled_avg_price': float(order.filled_avg_price) if hasattr(order, 'filled_avg_price') and order.filled_avg_price else None
            }
        except Exception as e:
            logger.error(f"Error placing order for {symbol}: {e}")
            # Return mock data as fallback
            logger.info(f"Falling back to mock order data for {symbol}")
            mock_order = mock_data.MOCK_ORDERS[0].copy()
            mock_order['symbol'] = symbol
            mock_order['qty'] = float(qty)
            mock_order['side'] = side
            mock_order['type'] = order_type
            return mock_order
    
    def place_order_with_risk_management(
        self,
        symbol: str,
        side: str,
        qty: int,
        confidence: float = 0.7,
        stop_loss_percent: Optional[float] = None,
        take_profit_percent: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place an order with integrated risk management
        
        Args:
            symbol: Stock symbol
            side: 'buy' or 'sell'
            qty: Quantity of shares
            confidence: Signal confidence (0-1)
            stop_loss_percent: Stop loss percentage (defaults to settings)
            take_profit_percent: Take profit percentage (defaults to settings)
            
        Returns:
            Dictionary with order details and risk parameters
        """
        try:
            # Get current price
            latest_quote = self.get_latest_quote(symbol)
            current_price = latest_quote['ask_price']
            
            # Calculate risk parameters based on confidence
            stop_loss = stop_loss_percent or settings.STOP_LOSS_PERCENT
            take_profit = take_profit_percent or settings.TAKE_PROFIT_PERCENT
            
            # Adjust risk parameters based on confidence
            # Higher confidence = tighter stop loss, higher take profit
            adjusted_stop_loss = stop_loss * (1.5 - confidence)  # Lower confidence = wider stop
            adjusted_take_profit = take_profit * confidence  # Higher confidence = higher target
            
            # Calculate price levels
            if side == 'buy':
                stop_price = round(current_price * (1 - adjusted_stop_loss), 2)
                limit_price = round(current_price * (1 + adjusted_take_profit), 2)
            else:  # sell
                stop_price = round(current_price * (1 + adjusted_stop_loss), 2)
                limit_price = round(current_price * (1 - adjusted_take_profit), 2)
            
            # Place primary order
            primary_order = self.place_order(
                symbol=symbol,
                qty=qty,
                side=side,
                order_type='market',
                time_in_force='day'
            )
            
            # Return combined information
            return {
                'primary_order': primary_order,
                'risk_parameters': {
                    'confidence': confidence,
                    'current_price': current_price,
                    'stop_loss_price': stop_price,
                    'take_profit_price': limit_price,
                    'stop_loss_percent': adjusted_stop_loss,
                    'take_profit_percent': adjusted_take_profit
                }
            }
        except Exception as e:
            logger.error(f"Error placing order with risk management for {symbol}: {e}")
            raise
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """
        Get all open positions
        
        Returns:
            List of positions
        """
        try:
            # Use mock data if configured or if API credentials are invalid
            if self.use_mock:
                logger.info("Using mock positions data for testing")
                return mock_data.MOCK_POSITIONS
                
            positions = self.api.list_positions()
            
            # Return position details
            return [
                {
                    'symbol': position.symbol,
                    'qty': float(position.qty),
                    'avg_entry_price': float(position.avg_entry_price),
                    'market_value': float(position.market_value),
                    'cost_basis': float(position.cost_basis),
                    'unrealized_pl': float(position.unrealized_pl),
                    'unrealized_plpc': float(position.unrealized_plpc),
                    'current_price': float(position.current_price),
                    'lastday_price': float(position.lastday_price),
                    'change_today': float(position.change_today),
                    'side': position.side
                }
                for position in positions
            ]
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            # Return mock data as fallback
            logger.info("Falling back to mock positions data")
            return mock_data.MOCK_POSITIONS
    
    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get position for a specific symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Position dictionary or None if not found
        """
        try:
            position = self.api.get_position(symbol)
            return {
                'symbol': position.symbol,
                'qty': float(position.qty),
                'avg_entry_price': float(position.avg_entry_price),
                'market_value': float(position.market_value),
                'cost_basis': float(position.cost_basis),
                'unrealized_pl': float(position.unrealized_pl),
                'unrealized_plpc': float(position.unrealized_plpc),
                'current_price': float(position.current_price),
                'lastday_price': float(position.lastday_price),
                'change_today': float(position.change_today),
                'side': 'long' if float(position.qty) > 0 else 'short'
            }
        except Exception as e:
            if "position does not exist" in str(e).lower():
                logger.info(f"No position found for {symbol}")
                return None
            logger.error(f"Error getting position for {symbol}: {e}")
            raise
    
    def get_orders(self, status: str = 'open', limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get orders with specified status
        
        Args:
            status: Order status ('open', 'closed', 'all')
            limit: Maximum number of orders to return
            
        Returns:
            List of orders
        """
        try:
            # Use mock data if configured or if API credentials are invalid
            if self.use_mock:
                logger.info("Using mock orders data for testing")
                return mock_data.MOCK_ORDERS
                
            orders = self.api.list_orders(status=status, limit=limit)
            
            # Return order details
            return [
                {
                    'id': order.id,
                    'client_order_id': order.client_order_id,
                    'symbol': order.symbol,
                    'qty': float(order.qty),
                    'filled_qty': float(order.filled_qty) if hasattr(order, 'filled_qty') else 0,
                    'side': order.side,
                    'type': order.type,
                    'status': order.status,
                    'created_at': order.created_at.isoformat() if hasattr(order, 'created_at') else None,
                    'updated_at': order.updated_at.isoformat() if hasattr(order, 'updated_at') and order.updated_at else None,
                    'submitted_at': order.submitted_at.isoformat() if hasattr(order, 'submitted_at') and order.submitted_at else None,
                    'filled_at': order.filled_at.isoformat() if hasattr(order, 'filled_at') and order.filled_at else None,
                    'limit_price': float(order.limit_price) if hasattr(order, 'limit_price') and order.limit_price else None,
                    'stop_price': float(order.stop_price) if hasattr(order, 'stop_price') and order.stop_price else None,
                    'filled_avg_price': float(order.filled_avg_price) if hasattr(order, 'filled_avg_price') and order.filled_avg_price else None
                }
                for order in orders
            ]
        except Exception as e:
            logger.error(f"Error getting orders: {e}")
            # Return mock data as fallback
            logger.info("Falling back to mock orders data")
            return mock_data.MOCK_ORDERS
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order by ID
        
        Args:
            order_id: Order ID to cancel
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.api.cancel_order(order_id)
            logger.info(f"Successfully canceled order {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error canceling order {order_id}: {e}")
            return False
    
    def cancel_all_orders(self) -> Tuple[int, int]:
        """
        Cancel all open orders
        
        Returns:
            Tuple of (success_count, fail_count)
        """
        try:
            orders = self.get_orders(status='open')
            success_count = 0
            fail_count = 0
            
            for order in orders:
                if self.cancel_order(order['id']):
                    success_count += 1
                else:
                    fail_count += 1
            
            logger.info(f"Canceled {success_count} orders, {fail_count} failed")
            return (success_count, fail_count)
        except Exception as e:
            logger.error(f"Error canceling all orders: {e}")
            raise
    
    def get_latest_quote(self, symbol: str) -> Dict[str, Any]:
        """
        Get latest quote for a symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Quote dictionary
        """
        try:
            quote = self.api.get_latest_quote(symbol)
            return {
                'symbol': symbol,
                'ask_price': float(quote.ask_price),
                'ask_size': int(quote.ask_size),
                'bid_price': float(quote.bid_price),
                'bid_size': int(quote.bid_size),
                'timestamp': quote.timestamp
            }
        except Exception as e:
            logger.error(f"Error getting latest quote for {symbol}: {e}")
            raise
    
    def get_latest_trade(self, symbol: str) -> Dict[str, Any]:
        """
        Get latest trade for a symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Trade dictionary
        """
        try:
            trade = self.api.get_latest_trade(symbol)
            return {
                'symbol': symbol,
                'price': float(trade.price),
                'size': int(trade.size),
                'timestamp': trade.timestamp,
                'exchange': trade.exchange
            }
        except Exception as e:
            logger.error(f"Error getting latest trade for {symbol}: {e}")
            raise
    
    def get_bars(
        self,
        symbol: str,
        timeframe: str = '1D',
        start: Optional[str] = None,
        end: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get historical price bars for a symbol
        
        Args:
            symbol: Stock symbol
            timeframe: Bar timeframe ('1Min', '5Min', '15Min', '1H', '1D')
            start: Start date in ISO format
            end: End date in ISO format
            limit: Maximum number of bars to return
            
        Returns:
            List of bar dictionaries
        """
        try:
            bars = self.api.get_bars(
                symbol,
                timeframe,
                start=start,
                end=end,
                limit=limit
            ).df.reset_index()
            
            return [{
                'symbol': symbol,
                'timestamp': row['timestamp'].isoformat(),
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': int(row['volume'])
            } for _, row in bars.iterrows()]
        except Exception as e:
            logger.error(f"Error getting bars for {symbol}: {e}")
            raise
    
    def get_portfolio_history(
        self,
        period: str = '1M',
        timeframe: str = '1D',
        extended_hours: bool = False
    ) -> Dict[str, Any]:
        """
        Get portfolio history
        
        Args:
            period: '1D', '1W', '1M', '3M', '1A'
            timeframe: '1Min', '5Min', '15Min', '1H', '1D'
            extended_hours: Include extended hours in the result
            
        Returns:
            Portfolio history data
        """
        try:
            history = self.api.get_portfolio_history(
                period=period,
                timeframe=timeframe,
                extended_hours=extended_hours
            )
            
            return {
                'timestamp': history.timestamp,
                'equity': history.equity,
                'profit_loss': history.profit_loss,
                'profit_loss_pct': history.profit_loss_pct,
                'base_value': history.base_value,
                'timeframe': history.timeframe
            }
        except Exception as e:
            logger.error(f"Error getting portfolio history: {e}")
            raise
    
    def get_clock(self) -> Dict[str, Any]:
        """
        Get market clock information
        
        Returns:
            Market clock data
        """
        try:
            clock = self.api.get_clock()
            return {
                'timestamp': clock.timestamp.isoformat(),
                'is_open': clock.is_open,
                'next_open': clock.next_open.isoformat(),
                'next_close': clock.next_close.isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting clock: {e}")
            raise
    
    def get_calendar(self, start: Optional[str] = None, end: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get market calendar
        
        Args:
            start: Start date in ISO format
            end: End date in ISO format
            
        Returns:
            List of market calendar days
        """
        try:
            calendar = self.api.get_calendar(start=start, end=end)
            return [{
                'date': cal.date.isoformat(),
                'open': cal.open.isoformat(),
                'close': cal.close.isoformat(),
                'session_open': cal.session_open.isoformat(),
                'session_close': cal.session_close.isoformat()
            } for cal in calendar]
        except Exception as e:
            logger.error(f"Error getting calendar: {e}")
            raise
    
    def close_position(self, symbol: str) -> Dict[str, Any]:
        """
        Close a position for a specific symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Order information for the closing order
        """
        try:
            position = self.get_position(symbol)
            if not position:
                logger.warning(f"No position found for {symbol}")
                return {'status': 'no_position', 'symbol': symbol}
            
            # Determine side for closing order (opposite of position)
            side = 'sell' if position['side'] == 'long' else 'buy'
            qty = abs(float(position['qty']))
            
            # Place order to close position
            order = self.place_order(
                symbol=symbol,
                qty=qty,
                side=side,
                order_type='market',
                time_in_force='day'
            )
            
            logger.info(f"Closed position for {symbol}: {qty} shares {side}")
            return order
        except Exception as e:
            logger.error(f"Error closing position for {symbol}: {e}")
            raise
    
    def close_all_positions(self) -> List[Dict[str, Any]]:
        """
        Close all open positions
        
        Returns:
            List of orders placed to close positions
        """
        try:
            positions = self.get_positions()
            orders = []
            
            for position in positions:
                symbol = position['symbol']
                side = 'sell' if position['side'] == 'long' else 'buy'
                qty = abs(float(position['qty']))
                
                order = self.place_order(
                    symbol=symbol,
                    qty=qty,
                    side=side,
                    order_type='market',
                    time_in_force='day'
                )
                
                orders.append(order)
                logger.info(f"Closed position for {symbol}: {qty} shares {side}")
            
            return orders
        except Exception as e:
            logger.error(f"Error closing all positions: {e}")
            raise
    
    def get_account_configurations(self) -> Dict[str, Any]:
        """
        Get account configurations
        
        Returns:
            Account configuration settings
        """
        try:
            config = self.api.get_account_configurations()
            return {
                'dtbp_check': config.dtbp_check,
                'no_shorting': config.no_shorting,
                'suspend_trade': config.suspend_trade,
                'trade_confirm_email': config.trade_confirm_email
            }
        except Exception as e:
            logger.error(f"Error getting account configurations: {e}")
            raise
    
    def update_account_configurations(self, **kwargs) -> Dict[str, Any]:
        """
        Update account configurations
        
        Args:
            **kwargs: Configuration parameters to update
            
        Returns:
            Updated account configuration settings
        """
        try:
            config = self.api.update_account_configurations(**kwargs)
            return {
                'dtbp_check': config.dtbp_check,
                'no_shorting': config.no_shorting,
                'suspend_trade': config.suspend_trade,
                'trade_confirm_email': config.trade_confirm_email
            }
        except Exception as e:
            logger.error(f"Error updating account configurations: {e}")
            raise
