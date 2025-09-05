"""
Enhanced Broker Manager Module

This module provides an enhanced broker manager with failover support
and separate priorities for trading and market data operations.
"""
import logging
import time
from typing import Dict, List, Any, Optional, Union, Tuple

# Import broker interfaces
from broker_integration import BrokerInterface, BrokerManager
from yfinance_api import YFinanceAPI

# Configure logging
logger = logging.getLogger("enhanced_broker_manager")

class EnhancedBrokerManager:
    """
    Enhanced broker manager with failover support and separate priorities
    for trading and market data operations.
    """
    
    def __init__(self):
        """Initialize enhanced broker manager"""
        # Dictionary of brokers by name
        self.brokers = {}
        
        # Separate priority lists for trading and market data
        self.trading_priority = []
        self.market_data_priority = []
        
        # Health status of brokers
        self.broker_health = {}
        
        # Last health check time
        self.last_health_check = 0
        self.health_check_interval = 300  # 5 minutes
    
    def add_broker(
        self, 
        name: str, 
        broker: BrokerInterface, 
        trading_priority: int = 999,
        market_data_priority: int = 999,
        is_default_for_trading: bool = False,
        is_default_for_market_data: bool = False
    ):
        """
        Add a broker to the manager with separate priorities for trading and market data
        
        Args:
            name: Unique name for the broker
            broker: Broker interface instance
            trading_priority: Priority for trading operations (lower is higher priority)
            market_data_priority: Priority for market data operations (lower is higher priority)
            is_default_for_trading: Whether this broker is the default for trading
            is_default_for_market_data: Whether this broker is the default for market data
        """
        # Add broker to dictionary
        self.brokers[name] = broker
        
        # Set initial health status
        self.broker_health[name] = {
            "status": "unknown",
            "last_check": time.time(),
            "error": None
        }
        
        # Add to trading priority list
        if trading_priority < 999:  # Only add if it supports trading
            self._add_to_priority_list(self.trading_priority, name, trading_priority)
            
            # Set as default if requested or if it's the first broker for trading
            if is_default_for_trading or not self.trading_priority:
                # Move to the front of the list
                if name in self.trading_priority:
                    self.trading_priority.remove(name)
                self.trading_priority.insert(0, name)
        
        # Add to market data priority list
        if market_data_priority < 999:  # Only add if it supports market data
            self._add_to_priority_list(self.market_data_priority, name, market_data_priority)
            
            # Set as default if requested or if it's the first broker for market data
            if is_default_for_market_data or not self.market_data_priority:
                # Move to the front of the list
                if name in self.market_data_priority:
                    self.market_data_priority.remove(name)
                self.market_data_priority.insert(0, name)
    
    def _add_to_priority_list(self, priority_list: List[str], name: str, priority: int):
        """Add a broker to a priority list at the specified priority"""
        # Find the right position based on priority
        position = 0
        while position < len(priority_list) and priority > position:
            position += 1
        
        # Insert at the right position
        priority_list.insert(position, name)
    
    def check_broker_health(self, name: str) -> bool:
        """
        Check the health of a specific broker
        
        Args:
            name: Name of the broker to check
            
        Returns:
            bool: True if broker is healthy, False otherwise
        """
        if name not in self.brokers:
            return False
        
        try:
            # Try to authenticate
            is_healthy = self.brokers[name].authenticate()
            
            # Update health status
            self.broker_health[name] = {
                "status": "healthy" if is_healthy else "unhealthy",
                "last_check": time.time(),
                "error": None if is_healthy else "Authentication failed"
            }
            
            return is_healthy
        except Exception as e:
            # Update health status with error
            self.broker_health[name] = {
                "status": "unhealthy",
                "last_check": time.time(),
                "error": str(e)
            }
            
            logger.error(f"Health check failed for broker {name}: {str(e)}")
            return False
    
    def check_all_broker_health(self) -> Dict[str, bool]:
        """
        Check the health of all brokers
        
        Returns:
            Dict[str, bool]: Dictionary of broker names to health status
        """
        results = {}
        for name in self.brokers:
            results[name] = self.check_broker_health(name)
        
        self.last_health_check = time.time()
        return results
    
    def get_broker_for_trading(self) -> Tuple[str, BrokerInterface]:
        """
        Get the highest priority healthy broker for trading operations
        
        Returns:
            Tuple[str, BrokerInterface]: Broker name and interface
        """
        # Check if we need to refresh health status
        current_time = time.time()
        if current_time - self.last_health_check > self.health_check_interval:
            self.check_all_broker_health()
        
        # Try brokers in priority order
        for name in self.trading_priority:
            # Check if broker is healthy
            if self.broker_health[name]["status"] == "healthy":
                return name, self.brokers[name]
            
            # If status is unknown or old, check health
            if (self.broker_health[name]["status"] == "unknown" or 
                current_time - self.broker_health[name]["last_check"] > self.health_check_interval):
                if self.check_broker_health(name):
                    return name, self.brokers[name]
        
        # If no healthy broker found, try to check all again
        self.check_all_broker_health()
        
        # Try one more time
        for name in self.trading_priority:
            if self.broker_health[name]["status"] == "healthy":
                return name, self.brokers[name]
        
        # No healthy broker found
        raise ValueError("No healthy broker available for trading")
    
    def get_broker_for_market_data(self) -> Tuple[str, BrokerInterface]:
        """
        Get the highest priority healthy broker for market data operations
        
        Returns:
            Tuple[str, BrokerInterface]: Broker name and interface
        """
        # Check if we need to refresh health status
        current_time = time.time()
        if current_time - self.last_health_check > self.health_check_interval:
            self.check_all_broker_health()
        
        # Try brokers in priority order
        for name in self.market_data_priority:
            # Check if broker is healthy
            if self.broker_health[name]["status"] == "healthy":
                return name, self.brokers[name]
            
            # If status is unknown or old, check health
            if (self.broker_health[name]["status"] == "unknown" or 
                current_time - self.broker_health[name]["last_check"] > self.health_check_interval):
                if self.check_broker_health(name):
                    return name, self.brokers[name]
        
        # If no healthy broker found, try to check all again
        self.check_all_broker_health()
        
        # Try one more time
        for name in self.market_data_priority:
            if self.broker_health[name]["status"] == "healthy":
                return name, self.brokers[name]
        
        # No healthy broker found
        raise ValueError("No healthy broker available for market data")
    
    def get_broker_status(self) -> Dict[str, Any]:
        """
        Get status information for all brokers
        
        Returns:
            Dict[str, Any]: Status information for all brokers
        """
        status = {
            "brokers": {},
            "trading_priority": self.trading_priority.copy(),
            "market_data_priority": self.market_data_priority.copy(),
            "last_health_check": self.last_health_check
        }
        
        for name, health in self.broker_health.items():
            status["brokers"][name] = {
                "status": health["status"],
                "last_check": health["last_check"],
                "error": health["error"],
                "trading_priority": self.trading_priority.index(name) if name in self.trading_priority else None,
                "market_data_priority": self.market_data_priority.index(name) if name in self.market_data_priority else None,
                "is_default_for_trading": self.trading_priority[0] == name if self.trading_priority else False,
                "is_default_for_market_data": self.market_data_priority[0] == name if self.market_data_priority else False
            }
        
        return status
    
    # Trading operations with failover
    def place_order(
        self,
        symbol: str,
        quantity: float,
        side: str,
        order_type: str,
        time_in_force: str = "day",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        broker_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Place an order with failover support
        
        Args:
            symbol: Symbol to trade
            quantity: Quantity to trade
            side: Order side (buy, sell)
            order_type: Order type (market, limit, stop, stop_limit)
            time_in_force: Time in force (day, gtc, ioc, fok)
            limit_price: Limit price for limit orders
            stop_price: Stop price for stop orders
            broker_name: Optional specific broker to use
            
        Returns:
            Dict[str, Any]: Order information
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return {"error": f"Broker {broker_name} not found"}
            
            broker = self.brokers[broker_name]
            try:
                return broker.place_order(
                    symbol=symbol,
                    qty=quantity,
                    side=side,
                    order_type=order_type,
                    time_in_force=time_in_force,
                    limit_price=limit_price,
                    stop_price=stop_price
                )
            except Exception as e:
                return {"error": f"Error placing order with {broker_name}: {str(e)}"}
        else:
            # Try to get a broker for trading with failover
            try:
                broker_name, broker = self.get_broker_for_trading()
                
                result = broker.place_order(
                    symbol=symbol,
                    qty=quantity,
                    side=side,
                    order_type=order_type,
                    time_in_force=time_in_force,
                    limit_price=limit_price,
                    stop_price=stop_price
                )
                
                # Add broker name to result
                if isinstance(result, dict):
                    result["broker"] = broker_name
                
                return result
            except Exception as e:
                return {"error": f"Error placing order: {str(e)}"}
    
    def cancel_order(self, order_id: str, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel an order with failover support
        
        Args:
            order_id: Order ID to cancel
            broker_name: Optional specific broker to use
            
        Returns:
            Dict[str, Any]: Result of cancel operation
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return {"error": f"Broker {broker_name} not found"}
            
            broker = self.brokers[broker_name]
            try:
                success = broker.cancel_order(order_id)
                return {"success": success, "broker": broker_name}
            except Exception as e:
                return {"error": f"Error cancelling order with {broker_name}: {str(e)}"}
        else:
            # Try to get a broker for trading with failover
            try:
                broker_name, broker = self.get_broker_for_trading()
                
                success = broker.cancel_order(order_id)
                return {"success": success, "broker": broker_name}
            except Exception as e:
                return {"error": f"Error cancelling order: {str(e)}"}
    
    def get_orders(self, status: Optional[str] = None, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get orders with failover support
        
        Args:
            status: Optional status filter
            broker_name: Optional specific broker to use
            
        Returns:
            List[Dict[str, Any]]: List of orders
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return []
            
            broker = self.brokers[broker_name]
            try:
                orders = broker.get_orders(status=status)
                
                # Add broker name to each order
                for order in orders:
                    order["broker"] = broker_name
                
                return orders
            except Exception as e:
                logger.error(f"Error getting orders from {broker_name}: {str(e)}")
                return []
        else:
            # Try to get a broker for trading with failover
            try:
                broker_name, broker = self.get_broker_for_trading()
                
                orders = broker.get_orders(status=status)
                
                # Add broker name to each order
                for order in orders:
                    order["broker"] = broker_name
                
                return orders
            except Exception as e:
                logger.error(f"Error getting orders: {str(e)}")
                return []
    
    def get_positions(self, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get positions with failover support
        
        Args:
            broker_name: Optional specific broker to use
            
        Returns:
            List[Dict[str, Any]]: List of positions
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return []
            
            broker = self.brokers[broker_name]
            try:
                positions = broker.get_positions()
                
                # Add broker name to each position
                for position in positions:
                    position["broker"] = broker_name
                
                return positions
            except Exception as e:
                logger.error(f"Error getting positions from {broker_name}: {str(e)}")
                return []
        else:
            # Try to get a broker for trading with failover
            try:
                broker_name, broker = self.get_broker_for_trading()
                
                positions = broker.get_positions()
                
                # Add broker name to each position
                for position in positions:
                    position["broker"] = broker_name
                
                return positions
            except Exception as e:
                logger.error(f"Error getting positions: {str(e)}")
                return []
    
    def get_account_info(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get account information with failover support
        
        Args:
            broker_name: Optional specific broker to use
            
        Returns:
            Dict[str, Any]: Account information
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return {"error": f"Broker {broker_name} not found"}
            
            broker = self.brokers[broker_name]
            try:
                account_info = broker.get_account_info()
                
                # Add broker name to account info
                account_info["broker"] = broker_name
                
                return account_info
            except Exception as e:
                return {"error": f"Error getting account info from {broker_name}: {str(e)}"}
        else:
            # Try to get a broker for trading with failover
            try:
                broker_name, broker = self.get_broker_for_trading()
                
                account_info = broker.get_account_info()
                
                # Add broker name to account info
                account_info["broker"] = broker_name
                
                return account_info
            except Exception as e:
                return {"error": f"Error getting account info: {str(e)}"}
    
    # Market data operations with failover
    def get_market_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        limit: int = 100,
        broker_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get market data with failover support
        
        Args:
            symbol: Symbol to get data for
            timeframe: Timeframe for data (1Min, 5Min, 15Min, 1H, 1D)
            limit: Maximum number of data points to return
            broker_name: Optional specific broker to use
            
        Returns:
            List[Dict[str, Any]]: Market data
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return []
            
            broker = self.brokers[broker_name]
            try:
                data = broker.get_market_data(symbol, timeframe, limit)
                
                # Add broker name to result metadata
                for item in data:
                    item["data_source"] = broker_name
                
                return data
            except Exception as e:
                logger.error(f"Error getting market data from {broker_name}: {str(e)}")
                return []
        else:
            # Try to get a broker for market data with failover
            try:
                broker_name, broker = self.get_broker_for_market_data()
                
                data = broker.get_market_data(symbol, timeframe, limit)
                
                # Add broker name to result metadata
                for item in data:
                    item["data_source"] = broker_name
                
                return data
            except Exception as e:
                logger.error(f"Error getting market data: {str(e)}")
                return []
    
    def get_company_info(self, symbol: str, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get company information with failover support
        
        Args:
            symbol: Symbol to get info for
            broker_name: Optional specific broker to use
            
        Returns:
            Dict[str, Any]: Company information
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return {}
            
            broker = self.brokers[broker_name]
            try:
                # Check if broker supports company info
                if hasattr(broker, "get_company_info"):
                    info = broker.get_company_info(symbol)
                    
                    # Add broker name to info
                    info["data_source"] = broker_name
                    
                    return info
                else:
                    return {}
            except Exception as e:
                logger.error(f"Error getting company info from {broker_name}: {str(e)}")
                return {}
        else:
            # Try to get a broker for market data with failover
            try:
                broker_name, broker = self.get_broker_for_market_data()
                
                # Check if broker supports company info
                if hasattr(broker, "get_company_info"):
                    info = broker.get_company_info(symbol)
                    
                    # Add broker name to info
                    info["data_source"] = broker_name
                    
                    return info
                else:
                    # Try next broker in priority list
                    for name in self.market_data_priority[1:]:
                        if name in self.brokers and hasattr(self.brokers[name], "get_company_info"):
                            try:
                                info = self.brokers[name].get_company_info(symbol)
                                
                                # Add broker name to info
                                info["data_source"] = name
                                
                                return info
                            except:
                                continue
                    
                    return {}
            except Exception as e:
                logger.error(f"Error getting company info: {str(e)}")
                return {}
    
    def get_news(self, symbol: str, limit: int = 10, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get news with failover support
        
        Args:
            symbol: Symbol to get news for
            limit: Maximum number of news items to return
            broker_name: Optional specific broker to use
            
        Returns:
            List[Dict[str, Any]]: News items
        """
        if broker_name:
            # Use specific broker if requested
            if broker_name not in self.brokers:
                return []
            
            broker = self.brokers[broker_name]
            try:
                # Check if broker supports news
                if hasattr(broker, "get_news"):
                    news = broker.get_news(symbol, limit)
                    
                    # Add broker name to each news item
                    for item in news:
                        item["data_source"] = broker_name
                    
                    return news
                else:
                    return []
            except Exception as e:
                logger.error(f"Error getting news from {broker_name}: {str(e)}")
                return []
        else:
            # Try to get a broker for market data with failover
            try:
                broker_name, broker = self.get_broker_for_market_data()
                
                # Check if broker supports news
                if hasattr(broker, "get_news"):
                    news = broker.get_news(symbol, limit)
                    
                    # Add broker name to each news item
                    for item in news:
                        item["data_source"] = broker_name
                    
                    return news
                else:
                    # Try next broker in priority list
                    for name in self.market_data_priority[1:]:
                        if name in self.brokers and hasattr(self.brokers[name], "get_news"):
                            try:
                                news = self.brokers[name].get_news(symbol, limit)
                                
                                # Add broker name to each news item
                                for item in news:
                                    item["data_source"] = name
                                
                                return news
                            except:
                                continue
                    
                    return []
            except Exception as e:
                logger.error(f"Error getting news: {str(e)}")
                return []
