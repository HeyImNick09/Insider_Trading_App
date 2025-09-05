"""
Broker Integration Module Part 1 for Insider Trading Application
Contains Alpaca and Interactive Brokers integration
"""
import os
import json
import time
import hmac
import base64
import hashlib
import logging
import requests
import urllib.parse
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
from abc import ABC, abstractmethod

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
    def place_order(self, symbol: str, qty: float, side: str, order_type: str, **kwargs) -> Dict[str, Any]:
        """Place an order"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        pass
    
    @abstractmethod
    def get_market_data(self, symbol: str, timeframe: str = "1D", limit: int = 100) -> List[Dict[str, Any]]:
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
class AlpacaAPI(BrokerInterface):
    """Alpaca API integration"""
    
    def __init__(self, api_key: str, api_secret: str, sandbox_mode: bool = True):
        """Initialize Alpaca API integration"""
        base_url = "https://paper-api.alpaca.markets" if sandbox_mode else "https://api.alpaca.markets"
        super().__init__(api_key, api_secret, base_url, sandbox_mode)
        self.data_url = "https://data.alpaca.markets"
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
            
            params = {}
            if status:
                params["status"] = status
            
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
        time_in_force: str = "day",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Place an order with Alpaca"""
        try:
            self._throttle_request()
            
            # Build order payload
            payload = {
                "symbol": symbol,
                "qty": str(qty),
                "side": side.lower(),
                "type": order_type.lower(),
                "time_in_force": time_in_force.lower()
            }
            
            # Add limit price if provided
            if limit_price is not None and order_type.lower() in ["limit", "stop_limit"]:
                payload["limit_price"] = str(limit_price)
            
            # Add stop price if provided
            if stop_price is not None and order_type.lower() in ["stop", "stop_limit"]:
                payload["stop_price"] = str(stop_price)
            
            response = self.session.post(f"{self.base_url}/v2/orders", json=payload)
            response.raise_for_status()
            
            order_data = response.json()
            logger.info(f"Order placed with Alpaca: {order_data['id']} for {symbol} {side} {qty}")
            
            return {
                "orderId": order_data["id"],
                "status": order_data["status"],
                "symbol": order_data["symbol"],
                "qty": order_data["qty"],
                "side": order_data["side"],
                "type": order_data["type"]
            }
        except Exception as e:
            logger.error(f"Failed to place Alpaca order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order with Alpaca"""
        try:
            self._throttle_request()
            response = self.session.delete(f"{self.base_url}/v2/orders/{order_id}")
            response.raise_for_status()
            logger.info(f"Order cancelled with Alpaca: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel Alpaca order: {str(e)}")
            return False
    
    def get_market_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get market data for a symbol from Alpaca"""
        try:
            self._throttle_request()
            
            # Parse timeframe
            if timeframe == "1D":
                timeframe = "1Day"
            elif timeframe == "1H":
                timeframe = "1Hour"
            elif timeframe == "5M":
                timeframe = "5Min"
            elif timeframe == "1M":
                timeframe = "1Min"
            
            # Calculate start and end dates
            end_date = datetime.now()
            start_date = end_date - timedelta(days=limit if timeframe == "1Day" else 30)
            
            params = {
                "start": start_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "end": end_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "timeframe": timeframe,
                "limit": limit
            }
            
            response = self.session.get(
                f"{self.data_url}/v2/stocks/{symbol}/bars",
                params=params
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get("bars", [])
        except Exception as e:
            logger.error(f"Failed to get Alpaca market data: {str(e)}")
            return []
