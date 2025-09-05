"""
Alpaca broker integration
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


class AlpacaBrokerIntegration(BrokerIntegrationBase):
    """
    Alpaca broker integration
    """
    
    def __init__(self, broker_connection_id: str, credentials: Dict[str, Any]):
        """
        Initialize Alpaca broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            credentials: Alpaca credentials (api_key, api_secret, paper_trading)
        """
        self.broker_connection_id = broker_connection_id
        self.api_key = credentials.get("api_key")
        self.api_secret = credentials.get("api_secret")
        self.paper_trading = credentials.get("paper_trading", True)
        
        # Set API URLs based on paper trading flag
        if self.paper_trading:
            self.base_url = "https://paper-api.alpaca.markets"
        else:
            self.base_url = "https://api.alpaca.markets"
        
        self.session = None
        self._connected = False
    
    async def connect(self) -> bool:
        """
        Connect to Alpaca API
        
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
                    "APCA-API-KEY-ID": self.api_key,
                    "APCA-API-SECRET-KEY": self.api_secret
                }
            )
            
            # Test connection
            async with self.session.get(f"{self.base_url}/v2/account") as response:
                if response.status == 401:
                    raise AuthenticationError("Invalid Alpaca API credentials")
                elif response.status != 200:
                    raise ConnectionError(f"Failed to connect to Alpaca API: {response.status}")
                
                # Connection successful
                self._connected = True
                return True
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to connect to Alpaca API: {str(e)}")
    
    async def disconnect(self) -> bool:
        """
        Disconnect from Alpaca API
        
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
        Check if connected to Alpaca API
        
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
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.get(f"{self.base_url}/v2/account") as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Alpaca account: {response.status}")
                
                account_data = await response.json()
                
                # Format account data
                return [{
                    "account_number": account_data["id"],
                    "account_name": account_data["account_number"],
                    "account_type": account_data["account_type"],
                    "currency": "USD",
                    "is_paper_trading": self.paper_trading,
                    "cash_balance": float(account_data["cash"]),
                    "equity_value": float(account_data["equity"]),
                    "total_value": float(account_data["portfolio_value"]),
                    "buying_power": float(account_data["buying_power"]),
                    "details": {
                        "status": account_data["status"],
                        "created_at": account_data["created_at"]
                    }
                }]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Alpaca account: {str(e)}")
    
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
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.get(f"{self.base_url}/v2/positions") as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Alpaca positions: {response.status}")
                
                positions_data = await response.json()
                
                # Format positions data
                return [{
                    "symbol": position["symbol"],
                    "quantity": float(position["qty"]),
                    "avg_price": float(position["avg_entry_price"]),
                    "market_value": float(position["market_value"]),
                    "cost_basis": float(position["cost_basis"]),
                    "unrealized_pl": float(position["unrealized_pl"]),
                    "unrealized_plpc": float(position["unrealized_plpc"]),
                    "current_price": float(position["current_price"]),
                    "change_today": float(position["change_today"]),
                    "side": "long" if float(position["qty"]) > 0 else "short"
                } for position in positions_data]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Alpaca positions: {str(e)}")
    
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
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            # Build query parameters
            params = {"limit": limit}
            if status:
                params["status"] = status
            
            async with self.session.get(
                f"{self.base_url}/v2/orders",
                params=params
            ) as response:
                if response.status != 200:
                    raise ConnectionError(f"Failed to get Alpaca orders: {response.status}")
                
                orders_data = await response.json()
                
                # Format orders data
                return [{
                    "order_id": order["id"],
                    "client_order_id": order["client_order_id"],
                    "symbol": order["symbol"],
                    "quantity": float(order["qty"]),
                    "filled_quantity": float(order["filled_qty"]),
                    "side": order["side"],
                    "order_type": order["type"],
                    "time_in_force": order["time_in_force"],
                    "limit_price": float(order["limit_price"]) if order["limit_price"] else None,
                    "stop_price": float(order["stop_price"]) if order["stop_price"] else None,
                    "status": order["status"],
                    "created_at": order["created_at"],
                    "updated_at": order["updated_at"],
                    "submitted_at": order["submitted_at"],
                    "filled_at": order["filled_at"],
                    "expired_at": order["expired_at"],
                    "canceled_at": order["canceled_at"],
                    "failed_at": order["failed_at"],
                    "asset_class": order["asset_class"],
                    "asset_id": order["asset_id"]
                } for order in orders_data]
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Alpaca orders: {str(e)}")
    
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
            raise ConnectionError("Not connected to Alpaca API")
        
        # Validate parameters
        if side not in ["buy", "sell"]:
            raise ValueError(f"Invalid side: {side}")
        
        if order_type not in ["market", "limit", "stop", "stop_limit"]:
            raise ValueError(f"Invalid order type: {order_type}")
        
        if time_in_force not in ["day", "gtc", "ioc", "fok"]:
            raise ValueError(f"Invalid time in force: {time_in_force}")
        
        # Build order data
        order_data = {
            "symbol": symbol,
            "qty": str(quantity),
            "side": side,
            "type": order_type,
            "time_in_force": time_in_force
        }
        
        if limit_price is not None and order_type in ["limit", "stop_limit"]:
            order_data["limit_price"] = str(limit_price)
        
        if stop_price is not None and order_type in ["stop", "stop_limit"]:
            order_data["stop_price"] = str(stop_price)
        
        try:
            async with self.session.post(
                f"{self.base_url}/v2/orders",
                json=order_data
            ) as response:
                if response.status != 200:
                    error_data = await response.json()
                    raise ConnectionError(f"Failed to place Alpaca order: {error_data}")
                
                order_response = await response.json()
                
                # Format order response
                return {
                    "order_id": order_response["id"],
                    "client_order_id": order_response["client_order_id"],
                    "symbol": order_response["symbol"],
                    "quantity": float(order_response["qty"]),
                    "filled_quantity": float(order_response["filled_qty"]),
                    "side": order_response["side"],
                    "order_type": order_response["type"],
                    "time_in_force": order_response["time_in_force"],
                    "limit_price": float(order_response["limit_price"]) if order_response["limit_price"] else None,
                    "stop_price": float(order_response["stop_price"]) if order_response["stop_price"] else None,
                    "status": order_response["status"],
                    "created_at": order_response["created_at"],
                    "updated_at": order_response["updated_at"]
                }
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to place Alpaca order: {str(e)}")
    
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
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.delete(
                f"{self.base_url}/v2/orders/{order_id}"
            ) as response:
                if response.status == 404:
                    return False
                elif response.status != 204:
                    error_data = await response.text()
                    raise ConnectionError(f"Failed to cancel Alpaca order: {error_data}")
                
                return True
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to cancel Alpaca order: {str(e)}")
    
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
            raise ConnectionError("Not connected to Alpaca API")
        
        try:
            async with self.session.get(
                f"{self.base_url}/v2/orders/{order_id}"
            ) as response:
                if response.status == 404:
                    return None
                elif response.status != 200:
                    error_data = await response.text()
                    raise ConnectionError(f"Failed to get Alpaca order: {error_data}")
                
                order_data = await response.json()
                
                # Format order data
                return {
                    "order_id": order_data["id"],
                    "client_order_id": order_data["client_order_id"],
                    "symbol": order_data["symbol"],
                    "quantity": float(order_data["qty"]),
                    "filled_quantity": float(order_data["filled_qty"]),
                    "side": order_data["side"],
                    "order_type": order_data["type"],
                    "time_in_force": order_data["time_in_force"],
                    "limit_price": float(order_data["limit_price"]) if order_data["limit_price"] else None,
                    "stop_price": float(order_data["stop_price"]) if order_data["stop_price"] else None,
                    "status": order_data["status"],
                    "created_at": order_data["created_at"],
                    "updated_at": order_data["updated_at"],
                    "submitted_at": order_data["submitted_at"],
                    "filled_at": order_data["filled_at"],
                    "expired_at": order_data["expired_at"],
                    "canceled_at": order_data["canceled_at"],
                    "failed_at": order_data["failed_at"],
                    "asset_class": order_data["asset_class"],
                    "asset_id": order_data["asset_id"]
                }
        
        except aiohttp.ClientError as e:
            raise ConnectionError(f"Failed to get Alpaca order: {str(e)}")
    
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
            event = order_data.get("event")
            order = order_data.get("order", {})
            
            if not order:
                logger.error(f"Missing order data in webhook: {order_data}")
                return False
            
            # Map Alpaca status to our status
            status_mapping = {
                "new": "new",
                "filled": "filled",
                "partially_filled": "partially_filled",
                "canceled": "canceled",
                "expired": "expired",
                "rejected": "rejected",
                "pending_new": "pending",
                "pending_cancel": "pending_cancel",
                "pending_replace": "pending_replace",
                "replaced": "replaced"
            }
            
            status = status_mapping.get(order.get("status"), "unknown")
            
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
                    filled_quantity=float(order.get("filled_qty", 0)),
                    average_price=float(order.get("filled_avg_price", 0)) if order.get("filled_avg_price") else None,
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
            account_id = account_data.get("id")
            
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
                
                # Update account balances
                await trading_account.update_balances(
                    db=session,
                    db_obj=accounts[0],
                    cash_balance=float(account_data.get("cash", 0)),
                    equity_value=float(account_data.get("equity", 0)),
                    total_value=float(account_data.get("portfolio_value", 0)),
                    buying_power=float(account_data.get("buying_power", 0))
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error updating account from webhook: {e}")
            return False
