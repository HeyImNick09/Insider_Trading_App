"""
Broker Integration Module for Insider Trading Application

This module provides integration with popular trading platforms via their APIs.
Supported brokers:
- Alpaca
- Interactive Brokers
- TD Ameritrade

The module provides a unified interface for:
- Account information
- Portfolio positions
- Order placement and management
- Market data access
- Trading signals based on insider filings
"""
import os
import json
import time
import hmac
import base64
import hashlib
import logging
import requests
import sqlite3
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger("broker_integration")

# Base Broker Interface
class BrokerInterface(ABC):
    """Abstract base class for broker integrations"""
    
    def __init__(self, api_key: str, api_secret: str, base_url: str, sandbox_mode: bool = True):
        """Initialize broker interface with API credentials"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.sandbox_mode = sandbox_mode
        self.session = requests.Session()
        self.last_request_time = 0
        self.rate_limit_delay = 0.2  # 200ms between requests to avoid rate limiting
    
    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the broker API"""
        pass
    
    @abstractmethod
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information"""
        pass
    
    @abstractmethod
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions"""
        pass
    
    @abstractmethod
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders with optional status filter"""
        pass
    
    @abstractmethod
    def place_order(
        self, 
        symbol: str, 
        qty: float, 
        side: str, 
        order_type: str, 
        time_in_force: str,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Place a new order"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order"""
        pass
    
    @abstractmethod
    def get_market_data(self, symbol: str, timeframe: str, limit: int) -> List[Dict[str, Any]]:
        """Get market data for a symbol"""
        pass
    
    def _throttle_request(self):
        """Throttle requests to avoid rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()

# Alpaca API Integration
class AlpacaBroker(BrokerInterface):
    """Alpaca API integration"""
    
    def __init__(self, api_key: str, api_secret: str, sandbox_mode: bool = True):
        """Initialize Alpaca broker integration"""
        base_url = "https://paper-api.alpaca.markets" if sandbox_mode else "https://api.alpaca.markets"
        super().__init__(api_key, api_secret, base_url, sandbox_mode)
        
        # Set up headers
        self.session.headers.update({
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.api_secret,
            "Content-Type": "application/json"
        })
    
    def authenticate(self) -> bool:
        """Authenticate with Alpaca API"""
        try:
            self._throttle_request()
            response = self.session.get(f"{self.base_url}/v2/account")
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Alpaca authentication failed: {str(e)}")
            return False
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Alpaca"""
        try:
            self._throttle_request()
            response = self.session.get(f"{self.base_url}/v2/account")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get Alpaca account info: {str(e)}")
            return {"error": str(e)}
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions from Alpaca"""
        try:
            self._throttle_request()
            response = self.session.get(f"{self.base_url}/v2/positions")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get Alpaca positions: {str(e)}")
            return []
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders from Alpaca with optional status filter"""
        try:
            self._throttle_request()
            params = {"status": status} if status else {}
            response = self.session.get(f"{self.base_url}/v2/orders", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get Alpaca orders: {str(e)}")
            return []
    
    def place_order(
        self, 
        symbol: str, 
        qty: float, 
        side: str, 
        order_type: str, 
        time_in_force: str,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Place a new order with Alpaca"""
        try:
            self._throttle_request()
            
            # Build order payload
            payload = {
                "symbol": symbol,
                "qty": str(qty),
                "side": side,
                "type": order_type,
                "time_in_force": time_in_force
            }
            
            # Add optional parameters
            if limit_price is not None:
                payload["limit_price"] = str(limit_price)
            
            if stop_price is not None:
                payload["stop_price"] = str(stop_price)
            
            response = self.session.post(f"{self.base_url}/v2/orders", json=payload)
            response.raise_for_status()
            
            order_data = response.json()
            logger.info(f"Order placed: {order_data['id']} for {symbol} {side} {qty}")
            return order_data
        except Exception as e:
            logger.error(f"Failed to place Alpaca order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order with Alpaca"""
        try:
            self._throttle_request()
            response = self.session.delete(f"{self.base_url}/v2/orders/{order_id}")
            response.raise_for_status()
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel Alpaca order: {str(e)}")
            return False
    
    def get_market_data(self, symbol: str, timeframe: str, limit: int) -> List[Dict[str, Any]]:
        """Get market data for a symbol from Alpaca"""
        try:
            self._throttle_request()
            
            # Validate timeframe
            valid_timeframes = ["1Min", "5Min", "15Min", "1H", "1D"]
            if timeframe not in valid_timeframes:
                timeframe = "1D"
            
            # Calculate date range
            end = datetime.now()
            start = end - timedelta(days=30)  # Default to 30 days
            
            params = {
                "symbols": symbol,
                "timeframe": timeframe,
                "start": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "limit": limit
            }
            
            response = self.session.get(f"{self.base_url}/v2/stocks/bars", params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get(symbol, [])
        except Exception as e:
            logger.error(f"Failed to get Alpaca market data: {str(e)}")
            return []

# Interactive Brokers API Integration
class InteractiveBrokersBroker(BrokerInterface):
    """Interactive Brokers API integration via Client Portal API"""
    
    def __init__(self, api_key: str, api_secret: str, sandbox_mode: bool = True):
        """Initialize Interactive Brokers integration"""
        # IB Client Portal API doesn't use traditional API keys
        # Instead, we use the session ID as the API key
        base_url = "https://localhost:5000/v1/portal" if sandbox_mode else "https://localhost:5000/v1/portal"
        super().__init__(api_key, api_secret, base_url, sandbox_mode)
        
        # Session token
        self.session_id = None
    
    def authenticate(self) -> bool:
        """Authenticate with Interactive Brokers Client Portal API"""
        try:
            self._throttle_request()
            
            # IB authentication is typically done through their Client Portal
            # This is a simplified version for demonstration
            response = self.session.post(
                f"{self.base_url}/iserver/auth/status",
                verify=False  # Local connection to IB Gateway
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("authenticated"):
                    return True
                else:
                    # Try to authenticate
                    auth_response = self.session.post(
                        f"{self.base_url}/iserver/authenticate",
                        verify=False
                    )
                    return auth_response.status_code == 200
            return False
        except Exception as e:
            logger.error(f"Interactive Brokers authentication failed: {str(e)}")
            return False
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from Interactive Brokers"""
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/portfolio/accounts",
                verify=False
            )
            response.raise_for_status()
            
            accounts = response.json()
            if accounts and len(accounts) > 0:
                account_id = accounts[0].get("id")
                
                # Get account summary
                summary_response = self.session.get(
                    f"{self.base_url}/portfolio/{account_id}/summary",
                    verify=False
                )
                summary_response.raise_for_status()
                
                return summary_response.json()
            return {}
        except Exception as e:
            logger.error(f"Failed to get Interactive Brokers account info: {str(e)}")
            return {"error": str(e)}
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions from Interactive Brokers"""
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/portfolio/positions",
                verify=False
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get Interactive Brokers positions: {str(e)}")
            return []
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders from Interactive Brokers with optional status filter"""
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/iserver/account/orders",
                verify=False
            )
            response.raise_for_status()
            
            orders = response.json()
            
            # Filter by status if provided
            if status and orders:
                filtered_orders = [order for order in orders if order.get('status') == status]
                return filtered_orders
            
            return orders
        except Exception as e:
            logger.error(f"Failed to get Interactive Brokers orders: {str(e)}")
            return []
    
    def place_order(
        self, 
        symbol: str, 
        qty: float, 
        side: str, 
        order_type: str, 
        time_in_force: str,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Place a new order with Interactive Brokers"""
        try:
            self._throttle_request()
            
            # Get contract ID for the symbol
            contract_response = self.session.post(
                f"{self.base_url}/iserver/secdef/search",
                json={"symbol": symbol},
                verify=False
            )
            contract_response.raise_for_status()
            
            contracts = contract_response.json()
            if not contracts or len(contracts) == 0:
                raise ValueError(f"Contract not found for symbol: {symbol}")
            
            contract_id = contracts[0].get("conid")
            
            # Build order payload
            payload = {
                "acctId": self.api_key,  # Using account ID
                "conid": contract_id,
                "orderType": order_type.upper(),
                "side": side.upper(),
                "quantity": qty,
                "tif": time_in_force
            }
            
            # Add optional parameters
            if limit_price is not None:
                payload["price"] = limit_price
            
            if stop_price is not None:
                payload["auxPrice"] = stop_price
            
            # Place order
            order_response = self.session.post(
                f"{self.base_url}/iserver/account/{self.api_key}/order",
                json=payload,
                verify=False
            )
            order_response.raise_for_status()
            
            order_data = order_response.json()
            logger.info(f"Order placed with Interactive Brokers for {symbol} {side} {qty}")
            return order_data
        except Exception as e:
            logger.error(f"Failed to place Interactive Brokers order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order with Interactive Brokers"""
        try:
            self._throttle_request()
            response = self.session.delete(
                f"{self.base_url}/iserver/account/{self.api_key}/order/{order_id}",
                verify=False
            )
            response.raise_for_status()
            logger.info(f"Order cancelled with Interactive Brokers: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel Interactive Brokers order: {str(e)}")
            return False
    
    def get_market_data(self, symbol: str, timeframe: str, limit: int) -> List[Dict[str, Any]]:
        """Get market data for a symbol from Interactive Brokers"""
        try:
            self._throttle_request()
            
            # Get contract ID for the symbol
            contract_response = self.session.post(
                f"{self.base_url}/iserver/secdef/search",
                json={"symbol": symbol},
                verify=False
            )
            contract_response.raise_for_status()
            
            contracts = contract_response.json()
            if not contracts or len(contracts) == 0:
                raise ValueError(f"Contract not found for symbol: {symbol}")
            
            contract_id = contracts[0].get("conid")
            
            # Map timeframe to IB period
            period_map = {
                "1Min": "1min",
                "5Min": "5min",
                "15Min": "15min",
                "1H": "1h",
                "1D": "1d"
            }
            period = period_map.get(timeframe, "1d")
            
            # Get market data
            params = {
                "conid": contract_id,
                "period": period,
                "bar": "1d",
                "outsideRth": True
            }
            
            data_response = self.session.get(
                f"{self.base_url}/iserver/marketdata/history",
                params=params,
                verify=False
            )
            data_response.raise_for_status()
            
            data = data_response.json()
            return data.get("data", [])
        except Exception as e:
            logger.error(f"Failed to get Interactive Brokers market data: {str(e)}")
            return []


# TD Ameritrade API Integration
class TDAmeritradeAPI(BrokerInterface):
    """TD Ameritrade API integration"""
    
    def __init__(self, client_id: str, refresh_token: str, redirect_uri: str, sandbox_mode: bool = True):
        """Initialize TD Ameritrade API integration"""
        super().__init__(client_id, refresh_token, "https://api.tdameritrade.com/v1", sandbox_mode)
        self.redirect_uri = redirect_uri
        self.access_token = None
        self.token_expiry = datetime.now()
        self.account_id = None
    
    def _refresh_access_token(self) -> bool:
        """Refresh the access token using the refresh token"""
        try:
            payload = {
                'grant_type': 'refresh_token',
                'refresh_token': self.api_secret,
                'client_id': f"{self.api_key}@AMER.OAUTHAP",
                'redirect_uri': self.redirect_uri
            }
            
            response = requests.post(
                'https://api.tdameritrade.com/v1/oauth2/token',
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                data=payload
            )
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data['access_token']
                # Set expiry time (usually 30 minutes)
                self.token_expiry = datetime.now() + timedelta(seconds=token_data['expires_in'] - 60)
                
                # Update session headers
                self.session.headers.update({
                    'Authorization': f'Bearer {self.access_token}'
                })
                
                return True
            else:
                logger.error(f"Failed to refresh TD Ameritrade token: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Error refreshing TD Ameritrade token: {str(e)}")
            return False
    
    def _ensure_token_valid(self) -> bool:
        """Ensure the access token is valid, refresh if needed"""
        if not self.access_token or datetime.now() >= self.token_expiry:
            return self._refresh_access_token()
        return True
    
    def authenticate(self) -> bool:
        """Authenticate with TD Ameritrade API"""
        if not self._ensure_token_valid():
            return False
            
        try:
            # Get accounts to verify authentication and set account_id
            self._throttle_request()
            response = self.session.get(f"{self.base_url}/accounts")
            response.raise_for_status()
            
            accounts = response.json()
            if accounts and len(accounts) > 0:
                self.account_id = accounts[0].get("securitiesAccount", {}).get("accountId")
                return True
            return False
        except Exception as e:
            logger.error(f"TD Ameritrade authentication failed: {str(e)}")
            return False
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information from TD Ameritrade"""
        if not self._ensure_token_valid() or not self.account_id:
            return {"error": "Authentication failed"}
        
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/accounts/{self.account_id}",
                params={"fields": "positions,orders"}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade account info: {str(e)}")
            return {"error": str(e)}
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions from TD Ameritrade"""
        if not self._ensure_token_valid() or not self.account_id:
            return []
        
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/accounts/{self.account_id}",
                params={"fields": "positions"}
            )
            response.raise_for_status()
            
            account_data = response.json()
            positions = []
            
            if "securitiesAccount" in account_data:
                securities_account = account_data["securitiesAccount"]
                if "positions" in securities_account:
                    positions = securities_account["positions"]
            
            return positions
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade positions: {str(e)}")
            return []
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders from TD Ameritrade with optional status filter"""
        if not self._ensure_token_valid() or not self.account_id:
            return []
        
        try:
            self._throttle_request()
            
            params = {"fromEnteredTime": (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")}
            if status:
                params["status"] = status
            
            response = self.session.get(
                f"{self.base_url}/accounts/{self.account_id}/orders",
                params=params
            )
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade orders: {str(e)}")
            return []
    
    def place_order(
        self, 
        symbol: str, 
        qty: float, 
        side: str, 
        order_type: str, 
        time_in_force: str,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Place a new order with TD Ameritrade"""
        if not self._ensure_token_valid() or not self.account_id:
            return {"error": "Authentication failed"}
        
        try:
            self._throttle_request()
            
            # Map side to TD Ameritrade instruction
            instruction_map = {
                "buy": "BUY",
                "sell": "SELL",
                "sell_short": "SELL_SHORT",
                "buy_to_cover": "BUY_TO_COVER"
            }
            instruction = instruction_map.get(side.lower(), "BUY")
            
            # Map order_type to TD Ameritrade order type
            order_type_map = {
                "market": "MARKET",
                "limit": "LIMIT",
                "stop": "STOP",
                "stop_limit": "STOP_LIMIT"
            }
            td_order_type = order_type_map.get(order_type.lower(), "MARKET")
            
            # Map time_in_force to TD Ameritrade duration
            duration_map = {
                "day": "DAY",
                "gtc": "GOOD_TILL_CANCEL",
                "fok": "FILL_OR_KILL",
                "ioc": "IMMEDIATE_OR_CANCEL"
            }
            duration = duration_map.get(time_in_force.lower(), "DAY")
            
            # Build order payload
            payload = {
                "orderType": td_order_type,
                "session": "NORMAL",
                "duration": duration,
                "orderStrategyType": "SINGLE",
                "orderLegCollection": [
                    {
                        "instruction": instruction,
                        "quantity": qty,
                        "instrument": {
                            "symbol": symbol,
                            "assetType": "EQUITY"
                        }
                    }
                ]
            }
            
            # Add price for limit orders
            if td_order_type == "LIMIT" and limit_price is not None:
                payload["price"] = limit_price
            
            # Add stop price for stop orders
            if td_order_type in ["STOP", "STOP_LIMIT"] and stop_price is not None:
                payload["stopPrice"] = stop_price
                
                # For STOP_LIMIT orders, we need both prices
                if td_order_type == "STOP_LIMIT" and limit_price is not None:
                    payload["price"] = limit_price
            
            response = self.session.post(
                f"{self.base_url}/accounts/{self.account_id}/orders",
                json=payload
            )
            response.raise_for_status()
            
            # TD Ameritrade returns 201 Created with no body on success
            if response.status_code == 201:
                order_id = response.headers.get("Location", "").split("/")[-1]
                logger.info(f"Order placed with TD Ameritrade: {order_id} for {symbol} {instruction} {qty}")
                return {"orderId": order_id, "status": "PLACED"}
            
            return {"error": "Unknown error placing order"}
        except Exception as e:
            logger.error(f"Failed to place TD Ameritrade order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order with TD Ameritrade"""
        if not self._ensure_token_valid() or not self.account_id:
            return False
        
        try:
            self._throttle_request()
            response = self.session.delete(
                f"{self.base_url}/accounts/{self.account_id}/orders/{order_id}"
            )
            response.raise_for_status()
            logger.info(f"Order cancelled with TD Ameritrade: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel TD Ameritrade order: {str(e)}")
            return False
    
    def get_market_data(self, symbol: str, timeframe: str, limit: int) -> List[Dict[str, Any]]:
        """Get market data for a symbol from TD Ameritrade"""
        if not self._ensure_token_valid():
            return []
        
        try:
            self._throttle_request()
            
            # Map timeframe to TD Ameritrade parameters
            period_type = "day"
            period = 10
            frequency_type = "minute"
            frequency = 5
            
            if timeframe == "1Min":
                frequency = 1
            elif timeframe == "5Min":
                frequency = 5
            elif timeframe == "15Min":
                frequency = 15
            elif timeframe == "1H":
                frequency_type = "minute"
                frequency = 30  # TD doesn't have 1H directly
            elif timeframe == "1D":
                frequency_type = "daily"
                frequency = 1
                period_type = "month"
                period = 1
            
            params = {
                "periodType": period_type,
                "period": period,
                "frequencyType": frequency_type,
                "frequency": frequency,
                "needExtendedHoursData": "true"
            }
            
            response = self.session.get(
                f"{self.base_url}/marketdata/{symbol}/pricehistory",
                params=params
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get("candles", [])
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade market data: {str(e)}")
            return []


# Unified Broker Interface
class BrokerManager:
    """Unified interface for managing multiple broker connections"""
    
    def __init__(self):
        """Initialize broker manager"""
        self.brokers = {}
        self.default_broker = None
    
    def add_broker(self, name: str, broker, is_default: bool = False):
        """Add a broker to the manager"""
        self.brokers[name] = broker
        
        # Set as default if requested or if it's the first broker
        if is_default or not self.default_broker:
            self.default_broker = name
    
    def get_broker(self, name: Optional[str] = None):
        """Get a broker by name or the default broker"""
        if name and name in self.brokers:
            return self.brokers[name]
        
        if self.default_broker:
            return self.brokers[self.default_broker]
        
        raise ValueError("No broker available")
    
    def list_brokers(self) -> List[str]:
        """List all available brokers"""
        return list(self.brokers.keys())
    
    def authenticate_all(self) -> Dict[str, bool]:
        """Authenticate with all brokers"""
        results = {}
        for name, broker in self.brokers.items():
            results[name] = broker.authenticate()
        return results
    
    def get_account_info(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """Get account information from a broker"""
        broker = self.get_broker(broker_name)
        return broker.get_account_info()
    
    def get_positions(self, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get current positions from a broker"""
        broker = self.get_broker(broker_name)
        return broker.get_positions()
    
    def get_orders(self, broker_name: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders from a broker with optional status filter"""
        broker = self.get_broker(broker_name)
        return broker.get_orders(status=status)
    
    def place_order(
        self,
        symbol: str,
        quantity: float,
        side: str,
        order_type: str,
        broker_name: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Place an order with a broker"""
        broker = self.get_broker(broker_name)
        
        # Standardize parameters for different brokers
        if hasattr(broker, "place_order"):
            return broker.place_order(
                symbol=symbol,
                qty=quantity,
                side=side,
                order_type=order_type,
                **kwargs
            )
        
        return {"error": "Broker does not support order placement"}
    
    def cancel_order(self, order_id: str, broker_name: Optional[str] = None) -> bool:
        """Cancel an order with a broker"""
        broker = self.get_broker(broker_name)
        return broker.cancel_order(order_id)
    
    def get_market_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        limit: int = 100,
        broker_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get market data from a broker"""
        broker = self.get_broker(broker_name)
        return broker.get_market_data(symbol, timeframe, limit)


# Trading signal generator based on insider filings
class InsiderTradingSignalGenerator:
    """Generate trading signals based on insider filings"""
    
    def __init__(self, db_path: str):
        """Initialize signal generator"""
        self.db_path = db_path
    
    def get_recent_insider_filings(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get recent insider filings from the database"""
        try:
            import sqlite3
            from datetime import datetime, timedelta
            
            # Calculate cutoff date
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            
            # Query database
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
            SELECT * FROM insider_filings
            WHERE filing_date >= ?
            ORDER BY filing_date DESC, transaction_value DESC
            """
            
            cursor.execute(query, (cutoff_date,))
            filings = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return filings
        except Exception as e:
            logger.error(f"Failed to get recent insider filings: {str(e)}")
            return []
    
    def generate_signals(self, risk_profile: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Generate trading signals based on insider filings and risk profile"""
        # Default risk profile if none provided
        if not risk_profile:
            risk_profile = {
                "max_position_size": 0.05,  # 5% of portfolio
                "max_sector_exposure": 0.20,  # 20% of portfolio
                "min_transaction_value": 100000,  # $100k minimum transaction value
                "min_insider_title_weight": 0.7,  # Minimum insider importance (0-1)
                "buy_threshold": 0.8,  # Confidence threshold for buy signals
                "sell_threshold": 0.7  # Confidence threshold for sell signals
            }
        
        # Get recent filings
        filings = self.get_recent_insider_filings(days=14)
        
        # Process filings to generate signals
        signals = []
        
        for filing in filings:
            # Skip small transactions
            if filing["transaction_value"] < risk_profile["min_transaction_value"]:
                continue
            
            # Calculate insider weight based on title
            insider_weight = self._calculate_insider_weight(filing["insider_title"])
            if insider_weight < risk_profile["min_insider_title_weight"]:
                continue
            
            # Calculate signal confidence
            confidence = self._calculate_signal_confidence(filing, insider_weight)
            
            # Determine signal type
            signal_type = None
            if filing["transaction_type"] == "P" and confidence >= risk_profile["buy_threshold"]:
                signal_type = "BUY"
            elif filing["transaction_type"] == "S" and confidence >= risk_profile["sell_threshold"]:
                signal_type = "SELL"
            
            if signal_type:
                # Calculate position size based on confidence and risk profile
                position_size = self._calculate_position_size(
                    confidence, 
                    risk_profile["max_position_size"]
                )
                
                signals.append({
                    "symbol": filing["ticker"],
                    "company_name": filing["company_name"],
                    "signal_type": signal_type,
                    "confidence": confidence,
                    "position_size": position_size,
                    "insider_name": filing["insider_name"],
                    "insider_title": filing["insider_title"],
                    "transaction_value": filing["transaction_value"],
                    "filing_date": filing["filing_date"],
                    "transaction_date": filing["transaction_date"],
                    "source_url": filing["sec_url"]
                })
        
        return signals
    
    def _calculate_insider_weight(self, title: str) -> float:
        """Calculate weight based on insider's title/position"""
        title = title.lower()
        
        if "ceo" in title or "chief executive" in title:
            return 1.0
        elif "cfo" in title or "chief financial" in title:
            return 0.9
        elif "coo" in title or "chief operating" in title:
            return 0.85
        elif "cto" in title or "chief technology" in title:
            return 0.8
        elif "president" in title:
            return 0.8
        elif "director" in title:
            return 0.7
        elif "vp" in title or "vice president" in title:
            return 0.6
        elif "officer" in title:
            return 0.5
        else:
            return 0.3
    
    def _calculate_signal_confidence(self, filing: Dict[str, Any], insider_weight: float) -> float:
        """Calculate confidence score for a trading signal"""
        # Base confidence from insider weight
        confidence = insider_weight * 0.6
        
        # Adjust based on transaction value
        if filing["transaction_value"] > 1000000:
            confidence += 0.3
        elif filing["transaction_value"] > 500000:
            confidence += 0.2
        elif filing["transaction_value"] > 200000:
            confidence += 0.1
        
        # Adjust based on transaction type
        if filing["transaction_type"] == "P":  # Purchase
            confidence += 0.1  # Purchases are more significant signals
        
        # Cap at 1.0
        return min(confidence, 1.0)
    
    def _calculate_position_size(self, confidence: float, max_size: float) -> float:
        """Calculate position size based on signal confidence"""
        # Scale position size by confidence
        return confidence * max_size
