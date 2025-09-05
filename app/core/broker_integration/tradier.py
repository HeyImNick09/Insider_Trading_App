"""
Tradier broker integration
"""
from typing import Dict, Any, List, Optional
import logging
import aiohttp
from datetime import datetime

from app.core.broker_integration.base import BrokerIntegrationBase
from app.core.broker_integration import AuthenticationError, ConnectionError
from app.db.session import get_async_session
from app.crud.crud_trading_account import trading_account
from app.crud.crud_order import order as order_crud
from app.schemas.order import OrderCreate, OrderUpdate

logger = logging.getLogger(__name__)


class TradierBrokerIntegration(BrokerIntegrationBase):
    """
    Tradier broker integration
    """
    
    def __init__(self, broker_connection_id: str, credentials: Dict[str, Any]):
        """
        Initialize Tradier broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            credentials: Tradier credentials (api_key, account_id, sandbox)
        """
        self.broker_connection_id = broker_connection_id
        self.api_key = credentials.get("api_key")
        self.account_id = credentials.get("account_id")
        self.sandbox = credentials.get("sandbox", True)
        
        # Set API URLs based on sandbox flag
        if self.sandbox:
            self.base_url = "https://sandbox.tradier.com/v1"
        else:
            self.base_url = "https://api.tradier.com/v1"
        
        self.session = None
        self._connected = False
    
    async def connect(self) -> bool:
        """
        Connect to Tradier API
        
        Returns:
            bool: True if connection successful, False otherwise
            
        Raises:
            AuthenticationError: If authentication fails
            ConnectionError: If connection fails
        """
        try:
            # Create session
            self.session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json"
                }
            )
            
            # Test connection by getting account info
            async with self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/balances"
            ) as response:
                if response.status == 401:
                    raise AuthenticationError("Invalid Tradier API credentials")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to connect to Tradier API: {response.status}")
                
                # Connection successful
                self._connected = True
                return True
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Tradier API: {str(e)}")
    
    async def disconnect(self) -> bool:
        """
        Disconnect from Tradier API
        
        Returns:
            bool: True if disconnection successful, False otherwise
        """
        if self.session:
            await self.session.close()
            self.session = None
        
        self._connected = False
        return True
    
    async def is_connected(self) -> bool:
        """
        Check if connected to Tradier API
        
        Returns:
            bool: True if connected, False otherwise
        """
        return self._connected and self.session is not None
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Get trading accounts
        
        Returns:
            List[Dict[str, Any]]: List of trading accounts
            
        Raises:
            ConnectionError: If not connected or request fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        try:
            async with self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/balances"
            ) as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Tradier account: {response.status}")
                
                response_data = await response.json()
                account_data = response_data.get("balances", {})
                
                # Format account data
                return [{
                    "account_number": self.account_id,
                    "account_name": account_data.get("account_number", self.account_id),
                    "account_type": account_data.get("type", "margin"),
                    "currency": "USD",
                    "is_paper_trading": self.sandbox,
                    "cash_balance": float(account_data.get("cash", 0)),
                    "equity_value": float(account_data.get("equity", 0)),
                    "total_value": float(account_data.get("total_equity", 0)),
                    "buying_power": float(account_data.get("margin", {}).get("option_buying_power", 0)),
                    "details": {
                        "status": "active",
                        "created_at": datetime.utcnow().isoformat()
                    }
                }]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Tradier account: {str(e)}")
    
    async def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get positions for account
        
        Args:
            account_id: Account ID
            
        Returns:
            List[Dict[str, Any]]: List of positions
            
        Raises:
            ConnectionError: If not connected or request fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        try:
            async with self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/positions"
            ) as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Tradier positions: {response.status}")
                
                response_data = await response.json()
                positions_data = response_data.get("positions", {}).get("position", [])
                
                # Ensure positions_data is a list
                if not isinstance(positions_data, list):
                    positions_data = [positions_data] if positions_data else []
                
                # Format positions data
                return [{
                    "symbol": position.get("symbol"),
                    "quantity": float(position.get("quantity", 0)),
                    "avg_price": float(position.get("cost_basis", 0)),
                    "market_value": float(position.get("cost_basis", 0)) * float(position.get("quantity", 0)),
                    "cost_basis": float(position.get("cost_basis", 0)) * float(position.get("quantity", 0)),
                    "unrealized_pl": 0.0,  # Not directly provided by Tradier
                    "unrealized_plpc": 0.0,  # Not directly provided by Tradier
                    "current_price": float(position.get("last_price", 0)),
                    "change_today": 0.0,  # Not directly provided by Tradier
                    "side": "long" if float(position.get("quantity", 0)) > 0 else "short"
                } for position in positions_data]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Tradier positions: {str(e)}")
    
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
            
        Raises:
            ConnectionError: If not connected or request fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        try:
            # Tradier doesn't support filtering by status or limit in the API
            async with self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/orders"
            ) as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Tradier orders: {response.status}")
                
                response_data = await response.json()
                orders_data = response_data.get("orders", {}).get("order", [])
                
                # Ensure orders_data is a list
                if not isinstance(orders_data, list):
                    orders_data = [orders_data] if orders_data else []
                
                # Filter by status if provided
                if status:
                    orders_data = [order for order in orders_data if order.get("status") == status]
                
                # Apply limit
                orders_data = orders_data[:limit]
                
                # Format orders data
                return [{
                    "order_id": str(order.get("id")),
                    "client_order_id": str(order.get("id")),  # Tradier doesn't have client order IDs
                    "symbol": order.get("symbol"),
                    "quantity": float(order.get("quantity", 0)),
                    "filled_quantity": float(order.get("filled_quantity", 0)),
                    "side": order.get("side", "").lower(),
                    "order_type": order.get("type", "").lower(),
                    "time_in_force": order.get("duration", "").lower(),
                    "limit_price": float(order.get("price", 0)) if order.get("price") else None,
                    "stop_price": float(order.get("stop", 0)) if order.get("stop") else None,
                    "status": order.get("status", "").lower(),
                    "created_at": order.get("create_date"),
                    "updated_at": order.get("transaction_date"),
                    "submitted_at": order.get("create_date"),
                    "filled_at": None,  # Not directly provided by Tradier
                    "expired_at": None,  # Not directly provided by Tradier
                    "canceled_at": None,  # Not directly provided by Tradier
                    "failed_at": None,  # Not directly provided by Tradier
                    "asset_class": "equity",  # Assuming equity
                    "asset_id": order.get("symbol")
                } for order in orders_data]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Tradier orders: {str(e)}")
    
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
            
        Raises:
            ConnectionError: If not connected or request fails
            ValueError: If invalid parameters
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        # Validate parameters
        if side not in ["buy", "sell"]:
            raise ValueError(f"Invalid side: {side}")
        
        if order_type not in ["market", "limit", "stop", "stop_limit"]:
            raise ValueError(f"Invalid order type: {order_type}")
        
        if time_in_force not in ["day", "gtc", "ioc", "fok"]:
            raise ValueError(f"Invalid time in force: {time_in_force}")
        
        # Map order type to Tradier format
        tradier_order_type = {
            "market": "market",
            "limit": "limit",
            "stop": "stop",
            "stop_limit": "stop_limit"
        }.get(order_type)
        
        # Build order data
        order_data = {
            "class": "equity",
            "symbol": symbol,
            "side": side,
            "quantity": str(int(quantity)),  # Tradier requires integer quantities
            "type": tradier_order_type,
            "duration": time_in_force
        }
        
        if limit_price is not None and order_type in ["limit", "stop_limit"]:
            order_data["price"] = str(limit_price)
        
        if stop_price is not None and order_type in ["stop", "stop_limit"]:
            order_data["stop"] = str(stop_price)
        
        try:
            async with self.session.post(
                f"{self.base_url}/accounts/{self.account_id}/orders",
                data=order_data
            ) as response:
                if response.status != 200:
                    error_data = await response.text()
                    raise ConnectionError(f"Failed to place Tradier order: {error_data}")
                
                order_response = await response.json()
                order_id = order_response.get("order", {}).get("id")
                
                if not order_id:
                    raise ConnectionError("Failed to get order ID from Tradier response")
                
                # Get order details
                return await self.get_order(account_id, str(order_id))
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to place Tradier order: {str(e)}")
    
    async def cancel_order(self, account_id: str, order_id: str) -> bool:
        """
        Cancel order
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            bool: True if cancellation successful, False otherwise
            
        Raises:
            ConnectionError: If not connected or request fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        try:
            async with self.session.delete(
                f"{self.base_url}/accounts/{self.account_id}/orders/{order_id}"
            ) as response:
                if response.status == 404:
                    return False
                elif response.status != 200:
                    error_data = await response.text()
                    raise ConnectionError(f"Failed to cancel Tradier order: {error_data}")
                
                return True
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to cancel Tradier order: {str(e)}")
    
    async def get_order(self, account_id: str, order_id: str) -> Dict[str, Any]:
        """
        Get order details
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            Dict[str, Any]: Order details
            
        Raises:
            ConnectionError: If not connected or request fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Tradier API")
        
        try:
            async with self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/orders/{order_id}"
            ) as response:
                if response.status == 404:
                    return None
                elif response.status != 200:
                    error_data = await response.text()
                    raise ConnectionError(f"Failed to get Tradier order: {error_data}")
                
                response_data = await response.json()
                order_data = response_data.get("order", {})
                
                # Format order data
                return {
                    "order_id": str(order_data.get("id")),
                    "client_order_id": str(order_data.get("id")),  # Tradier doesn't have client order IDs
                    "symbol": order_data.get("symbol"),
                    "quantity": float(order_data.get("quantity", 0)),
                    "filled_quantity": float(order_data.get("filled_quantity", 0)),
                    "side": order_data.get("side", "").lower(),
                    "order_type": order_data.get("type", "").lower(),
                    "time_in_force": order_data.get("duration", "").lower(),
                    "limit_price": float(order_data.get("price", 0)) if order_data.get("price") else None,
                    "stop_price": float(order_data.get("stop", 0)) if order_data.get("stop") else None,
                    "status": order_data.get("status", "").lower(),
                    "created_at": order_data.get("create_date"),
                    "updated_at": order_data.get("transaction_date"),
                    "submitted_at": order_data.get("create_date"),
                    "filled_at": None,  # Not directly provided by Tradier
                    "expired_at": None,  # Not directly provided by Tradier
                    "canceled_at": None,  # Not directly provided by Tradier
                    "failed_at": None,  # Not directly provided by Tradier
                    "asset_class": "equity",  # Assuming equity
                    "asset_id": order_data.get("symbol")
                }
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Tradier order: {str(e)}")
    
    async def update_order_from_webhook(self, order_id: str, order_data: Dict[str, Any]) -> bool:
        """
        Update order from webhook data
        
        Args:
            order_id: Order ID
            order_data: Order data from webhook
            
        Returns:
            bool: True if update successful, False otherwise
        """
        try:
            # Extract order details from webhook data
            event_type = order_data.get("event_type")
            order = order_data.get("order", {})
            
            if not order:
                logger.error(f"Missing order data in webhook: {order_data}")
                return False
            
            # Map Tradier status to our status
            status_mapping = {
                "filled": "filled",
                "partially_filled": "partially_filled",
                "canceled": "canceled",
                "expired": "expired",
                "rejected": "rejected",
                "submitted": "new",
                "pending": "pending",
                "open": "new"
            }
            
            status = status_mapping.get(order.get("status", "").lower(), "unknown")
            
            # Update order in database
            async for session in get_async_session():
                # Find order in database
                db_order = await order_crud.get_by_external_id(
                    db=session,
                    external_id=order_id
                )
                
                if not db_order:
                    logger.warning(f"Order not found in database: {order_id}")
                    return False
                
                # Update order
                order_update = OrderUpdate(
                    status=status,
                    filled_quantity=float(order.get("filled_quantity", 0)),
                    average_price=float(order.get("avg_fill_price", 0)) if order.get("avg_fill_price") else None,
                    last_update=datetime.utcnow()
                )
                
                await order_crud.update(
                    db=session,
                    db_obj=db_order,
                    obj_in=order_update
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error updating order from webhook: {e}")
            return False
    
    async def update_account_from_webhook(self, account_data: Dict[str, Any]) -> bool:
        """
        Update account from webhook data
        
        Args:
            account_data: Account data from webhook
            
        Returns:
            bool: True if update successful, False otherwise
        """
        try:
            # Extract account details from webhook data
            account_id = account_data.get("account_id")
            
            if not account_id:
                logger.error(f"Missing account ID in webhook: {account_data}")
                return False
            
            # Update account in database
            async for session in get_async_session():
                # Find account in database
                accounts = await trading_account.get_by_account_number(
                    db=session,
                    account_number=account_id
                )
                
                if not accounts:
                    logger.warning(f"Account not found in database: {account_id}")
                    return False
                
                # Extract balances from webhook data
                balances = account_data.get("balances", {})
                
                # Update account balances
                await trading_account.update_balances(
                    db=session,
                    db_obj=accounts[0],
                    cash_balance=float(balances.get("cash", 0)),
                    equity_value=float(balances.get("equity", 0)),
                    total_value=float(balances.get("total_equity", 0)),
                    buying_power=float(balances.get("margin", {}).get("option_buying_power", 0))
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error updating account from webhook: {e}")
            return False
