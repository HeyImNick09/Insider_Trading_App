"""
Broker integration service for connecting to trading platforms
"""
import abc
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List, Union, Type

from app.core.security.encryption import encryption_service
from app.core.broker_integration.tradier import TradierBrokerIntegration

from app.models.broker import (
    BrokerType, BrokerConnectionStatus, 
    AccountType, AccountStatus,
    AssetType, OrderSide, OrderType, OrderStatus, TimeInForce
)
from app.schemas.broker import (
    BrokerAuth, AlpacaAuth, InteractiveBrokersAuth, TDAmeritrade, 
    RobinhoodAuth, EtradeAuth, CustomBrokerAuth, TradierAuth,
    Quote, Bar, OrderBook
)


logger = logging.getLogger(__name__)


class BrokerIntegrationError(Exception):
    """Base exception for broker integration errors"""
    pass


class AuthenticationError(BrokerIntegrationError):
    """Authentication error"""
    pass


class ConnectionError(BrokerIntegrationError):
    """Connection error"""
    pass


class OrderError(BrokerIntegrationError):
    """Order error"""
    pass


class BaseBrokerIntegration(abc.ABC):
    """Base class for broker integrations"""
    
    broker_type: BrokerType
    
    def __init__(self, credentials: Dict[str, Any], encrypted: bool = False):
        """
        Initialize broker integration
        
        Args:
            credentials: Broker credentials
            encrypted: Whether the credentials are encrypted
        """
        # Decrypt credentials if they are encrypted
        if encrypted and credentials:
            self.credentials = encryption_service.decrypt(credentials)
        else:
            self.credentials = credentials
            
        self.client = None
        self.is_connected = False
    
    @abc.abstractmethod
    async def connect(self) -> bool:
        """
        Connect to broker API
        
        Returns:
            True if connected successfully, False otherwise
        """
        pass
    
    @abc.abstractmethod
    async def disconnect(self) -> bool:
        """
        Disconnect from broker API
        
        Returns:
            True if disconnected successfully, False otherwise
        """
        pass
    
    @abc.abstractmethod
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Get trading accounts
        
        Returns:
            List of trading accounts
        """
        pass
    
    @abc.abstractmethod
    async def get_account_balances(self, account_id: str) -> Dict[str, float]:
        """
        Get account balances
        
        Args:
            account_id: Account ID
            
        Returns:
            Account balances
        """
        pass
    
    @abc.abstractmethod
    async def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get positions for an account
        
        Args:
            account_id: Account ID
            
        Returns:
            List of positions
        """
        pass
    
    @abc.abstractmethod
    async def get_orders(self, account_id: str, status: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Get orders for an account
        
        Args:
            account_id: Account ID
            status: Filter by order status
            
        Returns:
            List of orders
        """
        pass
    
    @abc.abstractmethod
    async def place_order(
        self,
        account_id: str,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: float,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: TimeInForce = TimeInForce.DAY
    ) -> Dict[str, Any]:
        """
        Place an order
        
        Args:
            account_id: Account ID
            symbol: Symbol
            side: Order side
            order_type: Order type
            quantity: Quantity
            limit_price: Limit price
            stop_price: Stop price
            time_in_force: Time in force
            
        Returns:
            Order details
        """
        pass
    
    @abc.abstractmethod
    async def cancel_order(self, account_id: str, order_id: str) -> bool:
        """
        Cancel an order
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            True if canceled successfully, False otherwise
        """
        pass
    
    @abc.abstractmethod
    async def get_quote(self, symbol: str) -> Quote:
        """
        Get quote for a symbol
        
        Args:
            symbol: Symbol
            
        Returns:
            Quote
        """
        pass
    
    @abc.abstractmethod
    async def get_bars(
        self,
        symbol: str,
        timeframe: str,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[Bar]:
        """
        Get historical bars for a symbol
        
        Args:
            symbol: Symbol
            timeframe: Timeframe (e.g., "1m", "5m", "1h", "1d")
            start: Start time
            end: End time
            limit: Maximum number of bars
            
        Returns:
            List of bars
        """
        pass


class AlpacaBrokerIntegration(BaseBrokerIntegration):
    """Alpaca broker integration"""
    
    broker_type = BrokerType.ALPACA
    
    def __init__(self, credentials: Dict[str, Any]):
        """
        Initialize Alpaca broker integration
        
        Args:
            credentials: Alpaca credentials
        """
        super().__init__(credentials)
        
        # Validate credentials
        self.auth = AlpacaAuth(**credentials)
        
        # Initialize client
        try:
            # Import Alpaca SDK
            import alpaca_trade_api as tradeapi
            
            # Create client
            self.client = tradeapi.REST(
                key_id=self.auth.api_key,
                secret_key=self.auth.api_secret,
                base_url="https://paper-api.alpaca.markets" if self.auth.paper_trading else "https://api.alpaca.markets",
                api_version="v2"
            )
        except ImportError:
            logger.error("Alpaca SDK not installed")
            self.client = None
    
    async def connect(self) -> bool:
        """
        Connect to Alpaca API
        
        Returns:
            True if connected successfully, False otherwise
        """
        if not self.client:
            raise ConnectionError("Alpaca SDK not installed")
        
        try:
            # Test connection
            account = self.client.get_account()
            self.is_connected = True
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Alpaca: {str(e)}")
            self.is_connected = False
            raise AuthenticationError(f"Failed to authenticate with Alpaca: {str(e)}")
    
    async def disconnect(self) -> bool:
        """
        Disconnect from Alpaca API
        
        Returns:
            True if disconnected successfully, False otherwise
        """
        self.is_connected = False
        return True
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Get trading accounts
        
        Returns:
            List of trading accounts
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            account = self.client.get_account()
            
            return [{
                "account_number": account.id,
                "account_name": f"Alpaca {'Paper' if self.auth.paper_trading else 'Live'} Account",
                "account_type": AccountType.CASH if account.account_type == "cash" else AccountType.MARGIN,
                "status": AccountStatus.ACTIVE if account.status == "ACTIVE" else AccountStatus.INACTIVE,
                "currency": "USD",
                "cash_balance": float(account.cash),
                "equity_value": float(account.equity),
                "total_value": float(account.portfolio_value),
                "buying_power": float(account.buying_power),
                "is_paper_trading": self.auth.paper_trading,
                "details": {
                    "id": account.id,
                    "status": account.status,
                    "currency": account.currency,
                    "pattern_day_trader": account.pattern_day_trader,
                    "trading_blocked": account.trading_blocked,
                    "transfers_blocked": account.transfers_blocked,
                    "account_blocked": account.account_blocked,
                    "created_at": account.created_at,
                    "shorting_enabled": account.shorting_enabled,
                    "multiplier": account.multiplier,
                    "long_market_value": account.long_market_value,
                    "short_market_value": account.short_market_value,
                    "initial_margin": account.initial_margin,
                    "maintenance_margin": account.maintenance_margin,
                    "last_maintenance_margin": account.last_maintenance_margin,
                    "daytrading_buying_power": account.daytrading_buying_power,
                    "regt_buying_power": account.regt_buying_power
                }
            }]
        except Exception as e:
            logger.error(f"Failed to get Alpaca accounts: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca accounts: {str(e)}")
    
    async def get_account_balances(self, account_id: str) -> Dict[str, float]:
        """
        Get account balances
        
        Args:
            account_id: Account ID
            
        Returns:
            Account balances
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            account = self.client.get_account()
            
            return {
                "cash_balance": float(account.cash),
                "equity_value": float(account.equity),
                "total_value": float(account.portfolio_value),
                "buying_power": float(account.buying_power)
            }
        except Exception as e:
            logger.error(f"Failed to get Alpaca account balances: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca account balances: {str(e)}")
    
    async def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get positions for an account
        
        Args:
            account_id: Account ID
            
        Returns:
            List of positions
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            positions = self.client.list_positions()
            
            result = []
            for pos in positions:
                result.append({
                    "symbol": pos.symbol,
                    "asset_type": AssetType.STOCK,
                    "quantity": float(pos.qty),
                    "average_entry_price": float(pos.avg_entry_price),
                    "current_price": float(pos.current_price),
                    "market_value": float(pos.market_value),
                    "cost_basis": float(pos.cost_basis),
                    "unrealized_pl": float(pos.unrealized_pl),
                    "unrealized_pl_percent": float(pos.unrealized_plpc) * 100,
                    "details": {
                        "exchange": pos.exchange,
                        "asset_id": pos.asset_id,
                        "asset_class": pos.asset_class,
                        "side": pos.side,
                        "change_today": pos.change_today,
                        "lastday_price": pos.lastday_price,
                        "unrealized_intraday_pl": pos.unrealized_intraday_pl,
                        "unrealized_intraday_plpc": pos.unrealized_intraday_plpc
                    }
                })
            
            return result
        except Exception as e:
            logger.error(f"Failed to get Alpaca positions: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca positions: {str(e)}")
    
    async def get_orders(self, account_id: str, status: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Get orders for an account
        
        Args:
            account_id: Account ID
            status: Filter by order status
            
        Returns:
            List of orders
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            # Map status to Alpaca status
            status_map = {
                OrderStatus.PENDING: "new",
                OrderStatus.OPEN: "open",
                OrderStatus.FILLED: "filled",
                OrderStatus.PARTIALLY_FILLED: "partially_filled",
                OrderStatus.CANCELED: "canceled",
                OrderStatus.REJECTED: "rejected",
                OrderStatus.EXPIRED: "expired"
            }
            
            alpaca_status = None
            if status:
                alpaca_status = [status_map.get(s, s) for s in status]
            
            orders = self.client.list_orders(status=alpaca_status)
            
            result = []
            for order in orders:
                # Map Alpaca order type to our order type
                order_type = OrderType.MARKET
                if order.type == "limit":
                    order_type = OrderType.LIMIT
                elif order.type == "stop":
                    order_type = OrderType.STOP
                elif order.type == "stop_limit":
                    order_type = OrderType.STOP_LIMIT
                elif order.type == "trailing_stop":
                    order_type = OrderType.TRAILING_STOP
                
                # Map Alpaca order side to our order side
                side = OrderSide.BUY if order.side == "buy" else OrderSide.SELL
                
                # Map Alpaca time in force to our time in force
                time_in_force = TimeInForce.DAY
                if order.time_in_force == "gtc":
                    time_in_force = TimeInForce.GTC
                elif order.time_in_force == "ioc":
                    time_in_force = TimeInForce.IOC
                elif order.time_in_force == "fok":
                    time_in_force = TimeInForce.FOK
                elif order.time_in_force == "gtd":
                    time_in_force = TimeInForce.GTD
                
                # Map Alpaca order status to our order status
                order_status = OrderStatus.PENDING
                if order.status == "open":
                    order_status = OrderStatus.OPEN
                elif order.status == "filled":
                    order_status = OrderStatus.FILLED
                elif order.status == "partially_filled":
                    order_status = OrderStatus.PARTIALLY_FILLED
                elif order.status == "canceled":
                    order_status = OrderStatus.CANCELED
                elif order.status == "rejected":
                    order_status = OrderStatus.REJECTED
                elif order.status == "expired":
                    order_status = OrderStatus.EXPIRED
                
                result.append({
                    "broker_order_id": order.id,
                    "symbol": order.symbol,
                    "asset_type": AssetType.STOCK,
                    "side": side,
                    "type": order_type,
                    "quantity": float(order.qty),
                    "limit_price": float(order.limit_price) if order.limit_price else None,
                    "stop_price": float(order.stop_price) if order.stop_price else None,
                    "status": order_status,
                    "filled_quantity": float(order.filled_qty) if order.filled_qty else 0,
                    "average_fill_price": float(order.filled_avg_price) if order.filled_avg_price else None,
                    "time_in_force": time_in_force,
                    "submitted_at": order.submitted_at,
                    "filled_at": order.filled_at,
                    "canceled_at": order.canceled_at,
                    "expired_at": order.expired_at,
                    "details": {
                        "client_order_id": order.client_order_id,
                        "created_at": order.created_at,
                        "updated_at": order.updated_at,
                        "extended_hours": order.extended_hours,
                        "legs": order.legs
                    }
                })
            
            return result
        except Exception as e:
            logger.error(f"Failed to get Alpaca orders: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca orders: {str(e)}")
    
    async def place_order(
        self,
        account_id: str,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: float,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: TimeInForce = TimeInForce.DAY
    ) -> Dict[str, Any]:
        """
        Place an order
        
        Args:
            account_id: Account ID
            symbol: Symbol
            side: Order side
            order_type: Order type
            quantity: Quantity
            limit_price: Limit price
            stop_price: Stop price
            time_in_force: Time in force
            
        Returns:
            Order details
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            # Map our order type to Alpaca order type
            alpaca_order_type = "market"
            if order_type == OrderType.LIMIT:
                alpaca_order_type = "limit"
            elif order_type == OrderType.STOP:
                alpaca_order_type = "stop"
            elif order_type == OrderType.STOP_LIMIT:
                alpaca_order_type = "stop_limit"
            elif order_type == OrderType.TRAILING_STOP:
                alpaca_order_type = "trailing_stop"
            
            # Map our order side to Alpaca order side
            alpaca_side = "buy" if side == OrderSide.BUY else "sell"
            
            # Map our time in force to Alpaca time in force
            alpaca_time_in_force = "day"
            if time_in_force == TimeInForce.GTC:
                alpaca_time_in_force = "gtc"
            elif time_in_force == TimeInForce.IOC:
                alpaca_time_in_force = "ioc"
            elif time_in_force == TimeInForce.FOK:
                alpaca_time_in_force = "fok"
            elif time_in_force == TimeInForce.GTD:
                alpaca_time_in_force = "gtd"
            
            # Place order
            order = self.client.submit_order(
                symbol=symbol,
                qty=quantity,
                side=alpaca_side,
                type=alpaca_order_type,
                time_in_force=alpaca_time_in_force,
                limit_price=limit_price,
                stop_price=stop_price
            )
            
            # Map Alpaca order status to our order status
            order_status = OrderStatus.PENDING
            if order.status == "open":
                order_status = OrderStatus.OPEN
            elif order.status == "filled":
                order_status = OrderStatus.FILLED
            elif order.status == "partially_filled":
                order_status = OrderStatus.PARTIALLY_FILLED
            elif order.status == "canceled":
                order_status = OrderStatus.CANCELED
            elif order.status == "rejected":
                order_status = OrderStatus.REJECTED
            elif order.status == "expired":
                order_status = OrderStatus.EXPIRED
            
            return {
                "broker_order_id": order.id,
                "symbol": order.symbol,
                "asset_type": AssetType.STOCK,
                "side": side,
                "type": order_type,
                "quantity": float(order.qty),
                "limit_price": float(order.limit_price) if order.limit_price else None,
                "stop_price": float(order.stop_price) if order.stop_price else None,
                "status": order_status,
                "filled_quantity": float(order.filled_qty) if order.filled_qty else 0,
                "average_fill_price": float(order.filled_avg_price) if order.filled_avg_price else None,
                "time_in_force": time_in_force,
                "submitted_at": order.submitted_at,
                "filled_at": order.filled_at,
                "canceled_at": order.canceled_at,
                "expired_at": order.expired_at,
                "details": {
                    "client_order_id": order.client_order_id,
                    "created_at": order.created_at,
                    "updated_at": order.updated_at,
                    "extended_hours": order.extended_hours,
                    "legs": order.legs
                }
            }
        except Exception as e:
            logger.error(f"Failed to place Alpaca order: {str(e)}")
            raise OrderError(f"Failed to place Alpaca order: {str(e)}")
    
    async def cancel_order(self, account_id: str, order_id: str) -> bool:
        """
        Cancel an order
        
        Args:
            account_id: Account ID
            order_id: Order ID
            
        Returns:
            True if canceled successfully, False otherwise
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            self.client.cancel_order(order_id)
            return True
        except Exception as e:
            logger.error(f"Failed to cancel Alpaca order: {str(e)}")
            raise OrderError(f"Failed to cancel Alpaca order: {str(e)}")
    
    async def get_quote(self, symbol: str) -> Quote:
        """
        Get quote for a symbol
        
        Args:
            symbol: Symbol
            
        Returns:
            Quote
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            quote = self.client.get_latest_quote(symbol)
            
            return Quote(
                symbol=symbol,
                bid_price=float(quote.bp),
                ask_price=float(quote.ap),
                last_price=float(quote.ap),  # Use ask price as last price
                volume=int(quote.bv + quote.av),  # Sum of bid and ask volume
                timestamp=quote.t
            )
        except Exception as e:
            logger.error(f"Failed to get Alpaca quote: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca quote: {str(e)}")
    
    async def get_bars(
        self,
        symbol: str,
        timeframe: str,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[Bar]:
        """
        Get historical bars for a symbol
        
        Args:
            symbol: Symbol
            timeframe: Timeframe (e.g., "1m", "5m", "1h", "1d")
            start: Start time
            end: End time
            limit: Maximum number of bars
            
        Returns:
            List of bars
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            # Map timeframe to Alpaca timeframe
            timeframe_map = {
                "1m": "1Min",
                "5m": "5Min",
                "15m": "15Min",
                "30m": "30Min",
                "1h": "1Hour",
                "1d": "1Day"
            }
            
            alpaca_timeframe = timeframe_map.get(timeframe, timeframe)
            
            bars = self.client.get_bars(
                symbol,
                alpaca_timeframe,
                start=start,
                end=end,
                limit=limit
            ).df
            
            result = []
            for index, row in bars.iterrows():
                result.append(Bar(
                    symbol=symbol,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=int(row["volume"]),
                    timestamp=index.to_pydatetime()
                ))
            
            return result
        except Exception as e:
            logger.error(f"Failed to get Alpaca bars: {str(e)}")
            raise ConnectionError(f"Failed to get Alpaca bars: {str(e)}")


# Factory for creating broker integrations
class BrokerIntegrationFactory:
    """Factory for creating broker integrations"""
    
    _integrations: Dict[BrokerType, Type[BaseBrokerIntegration]] = {
        BrokerType.ALPACA: AlpacaBrokerIntegration,
        BrokerType.TRADIER: TradierBrokerIntegration
    }
    
    @classmethod
    def register_integration(cls, broker_type: BrokerType, integration_class: Type[BaseBrokerIntegration]) -> None:
        """
        Register a broker integration
        
        Args:
            broker_type: Broker type
            integration_class: Integration class
        """
        cls._integrations[broker_type] = integration_class
    
    @classmethod
    def create_integration(cls, broker_type: BrokerType, credentials: Dict[str, Any], encrypted: bool = False) -> BaseBrokerIntegration:
        """
        Create a broker integration
        
        Args:
            broker_type: Broker type
            credentials: Broker credentials
            encrypted: Whether the credentials are encrypted
            
        Returns:
            Broker integration
        """
        if broker_type not in cls._integrations:
            raise ValueError(f"Unsupported broker type: {broker_type}")
        
        return cls._integrations[broker_type](credentials, encrypted)


# Broker integration service
class BrokerIntegrationService:
    """Broker integration service"""
    
    def __init__(self):
        """Initialize broker integration service"""
        self._integrations: Dict[str, BaseBrokerIntegration] = {}
    
    async def create_integration(
        self,
        broker_connection_id: str,
        broker_type: BrokerType,
        credentials: Dict[str, Any],
        encrypted: bool = True
    ) -> BaseBrokerIntegration:
        """
        Create a broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            broker_type: Broker type
            credentials: Broker credentials
            encrypted: Whether the credentials are encrypted
            
        Returns:
            Broker integration
        """
        integration = BrokerIntegrationFactory.create_integration(broker_type, credentials, encrypted)
        self._integrations[broker_connection_id] = integration
        return integration
    
    def get_integration(self, broker_connection_id: str) -> Optional[BaseBrokerIntegration]:
        """
        Get a broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            Broker integration or None if not found
        """
        return self._integrations.get(broker_connection_id)
    
    async def connect(self, broker_connection_id: str) -> bool:
        """
        Connect to broker API
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            True if connected successfully, False otherwise
        """
        integration = self.get_integration(broker_connection_id)
        if not integration:
            raise ValueError(f"Broker integration not found: {broker_connection_id}")
        
        return await integration.connect()
    
    async def disconnect(self, broker_connection_id: str) -> bool:
        """
        Disconnect from broker API
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            True if disconnected successfully, False otherwise
        """
        integration = self.get_integration(broker_connection_id)
        if not integration:
            raise ValueError(f"Broker integration not found: {broker_connection_id}")
        
        return await integration.disconnect()
    
    async def remove_integration(self, broker_connection_id: str) -> bool:
        """
        Remove a broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            True if removed successfully, False otherwise
        """
        if broker_connection_id in self._integrations:
            await self._integrations[broker_connection_id].disconnect()
            del self._integrations[broker_connection_id]
            return True
        
        return False


# Create singleton instance
broker_integration_service = BrokerIntegrationService()
