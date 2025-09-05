"""
Base broker integration interface
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class BrokerIntegrationBase(ABC):
    """
    Base class for broker integrations
    """
    
    @abstractmethod
    async def connect(self) -> bool:
        """
        Connect to broker API
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """
        Disconnect from broker API
        
        Returns:
            bool: True if disconnection successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def is_connected(self) -> bool:
        """
        Check if connected to broker API
        
        Returns:
            bool: True if connected, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Get trading accounts
        
        Returns:
            List[Dict[str, Any]]: List of trading accounts
        """
        pass
    
    @abstractmethod
    async def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get positions for account
        
        Args:
            account_id: Account ID
            
        Returns:
            List[Dict[str, Any]]: List of positions
        """
        pass
    
    @abstractmethod
    async def get_orders(
        self, 
        account_id: str,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get orders for account
        
        Args:
            account_id: Account ID
            status: Order status filter
            limit: Maximum number of orders to return
            
        Returns:
            List[Dict[str, Any]]: List of orders
        """
        pass
    
    @abstractmethod
    async def place_order(
        self,
        account_id: str,
        symbol: str,
        quantity: float,
        side: str,
        order_type: str,
        time_in_force: str,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place order
        
        Args:
            account_id: Account ID
            symbol: Symbol
            quantity: Quantity
            side: Order side (buy/sell)
            order_type: Order type (market/limit/stop/stop_limit)
            time_in_force: Time in force (day/gtc/ioc/fok)
            limit_price: Limit price
            stop_price: Stop price
            
        Returns:
            Dict[str, Any]: Order details
        """
        pass
    
    @abstractmethod
    async def cancel_order(self, account_id: str, order_id: str) -> bool:
        """
        Cancel order
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            bool: True if cancellation successful, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_order(self, account_id: str, order_id: str) -> Dict[str, Any]:
        """
        Get order details
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            Dict[str, Any]: Order details
        """
        pass
    
    async def update_order_from_webhook(self, order_id: str, order_data: Dict[str, Any]) -> bool:
        """
        Update order from webhook data
        
        Args:
            order_id: Order ID
            order_data: Order data from webhook
            
        Returns:
            bool: True if update successful, False otherwise
        """
        # Default implementation - override in subclasses
        return False
    
    async def update_account_from_webhook(self, account_data: Dict[str, Any]) -> bool:
        """
        Update account from webhook data
        
        Args:
            account_data: Account data from webhook
            
        Returns:
            bool: True if update successful, False otherwise
        """
        # Default implementation - override in subclasses
        return False
    
    async def update_trade_from_webhook(self, order_id: str, trade_data: Dict[str, Any]) -> bool:
        """
        Update trade from webhook data
        
        Args:
            order_id: Order ID
            trade_data: Trade data from webhook
            
        Returns:
            bool: True if update successful, False otherwise
        """
        # Default implementation - override in subclasses
        return False
