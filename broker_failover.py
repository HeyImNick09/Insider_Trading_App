"""
Broker Failover Module for Insider Trading Application

This module provides failover capabilities for broker integrations.
If one broker API fails, the system will automatically try the next available broker.
"""
import logging
import time
from typing import Dict, List, Any, Optional, Callable, Tuple, Union

# Configure logging
logger = logging.getLogger("broker_failover")

class BrokerFailoverManager:
    """
    Manages broker failover to ensure continuous operation
    even if some broker APIs are unavailable
    """
    
    def __init__(self):
        """Initialize the failover manager"""
        self.brokers = {}
        self.broker_priority = []
        self.broker_health = {}
        self.market_data_priority = []
        self.last_health_check = {}
        self.health_check_interval = 300  # 5 minutes between health checks
    
    def add_broker(self, name: str, broker, priority: int = 100, market_data_priority: int = 100):
        """
        Add a broker to the failover manager with specified priorities
        
        Args:
            name: Unique name for the broker
            broker: Broker instance implementing BrokerInterface
            priority: Priority for trading operations (lower number = higher priority)
            market_data_priority: Priority for market data operations (lower number = higher priority)
        """
        self.brokers[name] = broker
        self.broker_health[name] = True  # Assume healthy initially
        self.last_health_check[name] = 0
        
        # Insert broker in priority list based on priority value
        self._insert_in_priority_list(self.broker_priority, name, priority)
        self._insert_in_priority_list(self.market_data_priority, name, market_data_priority)
        
        logger.info(f"Added broker {name} with priority {priority}, market data priority {market_data_priority}")
    
    def _insert_in_priority_list(self, priority_list: List[str], name: str, priority: int):
        """Insert broker name in the priority list at the correct position"""
        # Find position to insert based on priority
        for i, broker_name in enumerate(priority_list):
            broker_priority = next((p for n, p in enumerate(priority_list) if n == i), 999)
            if priority < broker_priority:
                priority_list.insert(i, (name, priority))
                return
        
        # If not inserted, append to the end
        priority_list.append((name, priority))
    
    def check_broker_health(self, name: str) -> bool:
        """
        Check if a broker is healthy by attempting to authenticate
        
        Args:
            name: Name of the broker to check
            
        Returns:
            bool: True if broker is healthy, False otherwise
        """
        current_time = time.time()
        
        # Only check health if enough time has passed since last check
        if current_time - self.last_health_check.get(name, 0) < self.health_check_interval:
            return self.broker_health.get(name, False)
        
        try:
            broker = self.brokers.get(name)
            if not broker:
                return False
            
            # Try to authenticate
            is_healthy = broker.authenticate()
            
            # Update health status and last check time
            self.broker_health[name] = is_healthy
            self.last_health_check[name] = current_time
            
            if not is_healthy:
                logger.warning(f"Broker {name} is unhealthy, will be skipped in failover")
            
            return is_healthy
        except Exception as e:
            logger.error(f"Error checking health for broker {name}: {str(e)}")
            self.broker_health[name] = False
            self.last_health_check[name] = current_time
            return False
    
    def get_healthy_broker_for_trading(self) -> Tuple[Optional[str], Any]:
        """
        Get the highest priority healthy broker for trading operations
        
        Returns:
            Tuple containing broker name and broker instance, or (None, None) if no healthy broker
        """
        for name, _ in self.broker_priority:
            if self.check_broker_health(name):
                return name, self.brokers[name]
        
        logger.error("No healthy brokers available for trading")
        return None, None
    
    def get_healthy_broker_for_market_data(self) -> Tuple[Optional[str], Any]:
        """
        Get the highest priority healthy broker for market data operations
        
        Returns:
            Tuple containing broker name and broker instance, or (None, None) if no healthy broker
        """
        for name, _ in self.market_data_priority:
            if self.check_broker_health(name):
                return name, self.brokers[name]
        
        logger.error("No healthy brokers available for market data")
        return None, None
    
    def execute_with_failover(self, operation: str, *args, **kwargs) -> Any:
        """
        Execute an operation with automatic failover if a broker fails
        
        Args:
            operation: Name of the operation to execute (e.g., 'place_order', 'get_market_data')
            *args, **kwargs: Arguments to pass to the operation
            
        Returns:
            Result of the operation or error dict if all brokers fail
        """
        # Determine if this is a trading or market data operation
        is_market_data = operation in ['get_market_data', 'get_company_info', 'get_financial_data', 'get_news']
        
        # Get the appropriate priority list
        priority_list = self.market_data_priority if is_market_data else self.broker_priority
        
        # Try each broker in priority order
        for name, _ in priority_list:
            if not self.check_broker_health(name):
                continue
                
            broker = self.brokers[name]
            
            # Check if broker supports this operation
            if not hasattr(broker, operation):
                logger.warning(f"Broker {name} does not support operation {operation}, trying next broker")
                continue
            
            try:
                # Get the method and execute it
                method = getattr(broker, operation)
                result = method(*args, **kwargs)
                
                # Check if result indicates an error
                if isinstance(result, dict) and 'error' in result:
                    logger.warning(f"Broker {name} returned error for {operation}: {result['error']}")
                    continue
                
                # If we got here, the operation was successful
                return result
            except Exception as e:
                logger.error(f"Error executing {operation} with broker {name}: {str(e)}")
                # Mark broker as unhealthy
                self.broker_health[name] = False
                continue
        
        # If we get here, all brokers failed
        error_msg = f"All brokers failed to execute {operation}"
        logger.error(error_msg)
        return {"error": error_msg}
    
    def get_broker_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get status information for all brokers
        
        Returns:
            Dict with broker status information
        """
        status = {}
        
        for name, broker in self.brokers.items():
            # Force health check
            is_healthy = self.check_broker_health(name)
            
            # Get broker type
            broker_type = broker.__class__.__name__
            
            # Get trading and market data priorities
            trading_priority = next((p for n, p in self.broker_priority if n == name), 999)
            market_data_priority = next((p for n, p in self.market_data_priority if n == name), 999)
            
            status[name] = {
                "healthy": is_healthy,
                "type": broker_type,
                "trading_priority": trading_priority,
                "market_data_priority": market_data_priority,
                "last_health_check": self.last_health_check.get(name, 0)
            }
        
        return status
