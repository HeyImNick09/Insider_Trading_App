"""
Enhanced Broker Manager with Failover Support for Insider Trading Application

This module provides a unified interface for managing multiple broker connections
with automatic failover capabilities.
"""
import logging
import time
from typing import Dict, List, Any, Optional, Union, Tuple

# Import the broker interface
from broker_integration import BrokerInterface
from broker_failover import BrokerFailoverManager

# Configure logging
logger = logging.getLogger("broker_manager")

class EnhancedBrokerManager:
    """
    Enhanced unified interface for managing multiple broker connections
    with automatic failover support
    """
    
    def __init__(self):
        """Initialize enhanced broker manager"""
        self.brokers = {}
        self.default_broker = None
        self.default_market_data_source = None
        self.failover_manager = BrokerFailoverManager()
    
    def add_broker(
        self,
        name: str,
        broker: BrokerInterface,
        is_default: bool = False,
        is_default_market_data: bool = False,
        trading_priority: int = 100,
        market_data_priority: int = 100
    ):
        """
        Add a broker to the manager
        
        Args:
            name: Unique name for the broker
            broker: Broker instance implementing BrokerInterface
            is_default: Whether this broker should be the default for trading
            is_default_market_data: Whether this broker should be the default for market data
            trading_priority: Priority for trading operations (lower number = higher priority)
            market_data_priority: Priority for market data operations (lower number = higher priority)
        """
        self.brokers[name] = broker
        
        # Set as default if requested or if it's the first broker
        if is_default or not self.default_broker:
            self.default_broker = name
            
        # Set as default market data source if requested
        if is_default_market_data or not self.default_market_data_source:
            self.default_market_data_source = name
        
        # Add to failover manager
        self.failover_manager.add_broker(
            name=name,
            broker=broker,
            priority=trading_priority,
            market_data_priority=market_data_priority
        )
        
        logger.info(f"Added broker {name} to enhanced broker manager")
    
    def get_broker(self, broker_name: Optional[str] = None) -> BrokerInterface:
        """
        Get a broker by name or the default broker
        
        Args:
            broker_name: Name of the broker to get, or None for default
            
        Returns:
            Broker instance
            
        Raises:
            ValueError: If broker not found
        """
        name = broker_name if broker_name else self.default_broker
        
        if not name or name not in self.brokers:
            raise ValueError(f"Broker {name} not found")
            
        return self.brokers[name]
    
    def authenticate(self, broker_name: Optional[str] = None) -> bool:
        """
        Authenticate with a broker
        
        Args:
            broker_name: Name of the broker to authenticate with, or None for default
            
        Returns:
            True if authentication successful, False otherwise
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.authenticate()
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("authenticate")
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return False
    
    def get_account_info(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get account information from a broker
        
        Args:
            broker_name: Name of the broker to get account info from, or None for failover
            
        Returns:
            Account information
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.get_account_info()
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("get_account_info")
        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return {"error": str(e)}
    
    def get_positions(self, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get positions from a broker
        
        Args:
            broker_name: Name of the broker to get positions from, or None for failover
            
        Returns:
            List of positions
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.get_positions()
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("get_positions")
        except Exception as e:
            logger.error(f"Error getting positions: {str(e)}")
            return [{"error": str(e)}]
    
    def get_orders(
        self,
        status: Optional[str] = None,
        broker_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get orders from a broker
        
        Args:
            status: Filter orders by status
            broker_name: Name of the broker to get orders from, or None for failover
            
        Returns:
            List of orders
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.get_orders(status)
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("get_orders", status)
        except Exception as e:
            logger.error(f"Error getting orders: {str(e)}")
            return [{"error": str(e)}]
    
    def place_order(
        self,
        symbol: str,
        qty: float,
        side: str,
        order_type: str,
        time_in_force: str = "day",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        broker_name: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Place an order with a broker
        
        Args:
            symbol: Symbol to trade
            qty: Quantity to trade
            side: Order side (buy/sell)
            order_type: Order type (market/limit/stop/etc)
            time_in_force: Time in force (day/gtc/etc)
            limit_price: Limit price for limit orders
            stop_price: Stop price for stop orders
            broker_name: Name of the broker to place order with, or None for failover
            **kwargs: Additional broker-specific parameters
            
        Returns:
            Order information
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.place_order(
                    symbol=symbol,
                    qty=qty,
                    side=side,
                    order_type=order_type,
                    time_in_force=time_in_force,
                    limit_price=limit_price,
                    stop_price=stop_price,
                    **kwargs
                )
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover(
                "place_order",
                symbol=symbol,
                qty=qty,
                side=side,
                order_type=order_type,
                time_in_force=time_in_force,
                limit_price=limit_price,
                stop_price=stop_price,
                **kwargs
            )
        except Exception as e:
            logger.error(f"Error placing order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str, broker_name: Optional[str] = None) -> bool:
        """
        Cancel an order with a broker
        
        Args:
            order_id: ID of the order to cancel
            broker_name: Name of the broker to cancel order with, or None for failover
            
        Returns:
            True if cancellation successful, False otherwise
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.cancel_order(order_id)
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("cancel_order", order_id)
        except Exception as e:
            logger.error(f"Error canceling order: {str(e)}")
            return False
    
    def get_market_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        limit: int = 100,
        broker_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get market data from a broker or market data source
        
        Args:
            symbol: Symbol to get data for
            timeframe: Timeframe for data
            limit: Maximum number of data points
            broker_name: Name of the broker to get data from, or None for failover
            
        Returns:
            List of market data points
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                return broker.get_market_data(symbol, timeframe, limit)
            
            # Otherwise use failover with market data priority
            return self.failover_manager.execute_with_failover(
                "get_market_data",
                symbol,
                timeframe,
                limit
            )
        except Exception as e:
            logger.error(f"Error getting market data: {str(e)}")
            return [{"error": str(e)}]
    
    def get_company_info(self, symbol: str, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get company information for a symbol
        
        Args:
            symbol: Symbol to get company info for
            broker_name: Name of the broker to get info from, or None for failover
            
        Returns:
            Company information
        """
        try:
            # Try with specified broker first
            if broker_name:
                broker = self.get_broker(broker_name)
                if hasattr(broker, "get_company_info"):
                    return broker.get_company_info(symbol)
                else:
                    return {"error": "Selected broker does not support company information"}
            
            # Otherwise use failover
            return self.failover_manager.execute_with_failover("get_company_info", symbol)
        except Exception as e:
            logger.error(f"Error getting company info: {str(e)}")
            return {"error": str(e)}
    
    def get_broker_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get status information for all brokers
        
        Returns:
            Dict with broker status information
        """
        return self.failover_manager.get_broker_status()
