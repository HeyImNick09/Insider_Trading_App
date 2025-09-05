"""
Broker Integration Module Part 2 for Insider Trading Application
Contains TD Ameritrade integration and unified broker interface
"""
import os
import json
import time
import logging
import requests
import urllib.parse
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger("broker_integration")

# TD Ameritrade API Integration
class TDAmeritradeAPI:
    """TD Ameritrade API integration"""
    
    def __init__(self, client_id: str, refresh_token: str, redirect_uri: str, sandbox_mode: bool = True):
        """Initialize TD Ameritrade API integration"""
        self.client_id = client_id
        self.refresh_token = refresh_token
        self.redirect_uri = redirect_uri
        self.sandbox_mode = sandbox_mode
        self.base_url = "https://api.tdameritrade.com/v1"
        self.session = requests.Session()
        self.access_token = None
        self.token_expiry = datetime.now()
        self.last_request_time = 0
        self.rate_limit_delay = 0.5  # 500ms between requests to avoid rate limiting
    
    def _throttle_request(self):
        """Throttle requests to avoid rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _refresh_access_token(self) -> bool:
        """Refresh the access token using the refresh token"""
        try:
            payload = {
                'grant_type': 'refresh_token',
                'refresh_token': self.refresh_token,
                'client_id': f"{self.client_id}@AMER.OAUTHAP",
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
        return self._ensure_token_valid()
    
    def get_account_info(self, account_id: str) -> Dict[str, Any]:
        """Get account information from TD Ameritrade"""
        if not self._ensure_token_valid():
            return {"error": "Authentication failed"}
        
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/accounts/{account_id}",
                params={"fields": "positions,orders"}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade account info: {str(e)}")
            return {"error": str(e)}
    
    def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        """Get current positions from TD Ameritrade"""
        if not self._ensure_token_valid():
            return []
        
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/accounts/{account_id}",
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
    
    def get_orders(self, account_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders from TD Ameritrade with optional status filter"""
        if not self._ensure_token_valid():
            return []
        
        try:
            self._throttle_request()
            
            params = {"fromEnteredTime": (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")}
            if status:
                params["status"] = status
            
            response = self.session.get(
                f"{self.base_url}/accounts/{account_id}/orders",
                params=params
            )
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade orders: {str(e)}")
            return []
    
    def place_order(
        self,
        account_id: str,
        symbol: str,
        quantity: int,
        instruction: str,  # BUY, SELL, BUY_TO_COVER, SELL_SHORT
        order_type: str,   # MARKET, LIMIT, STOP, STOP_LIMIT
        session: str = "NORMAL",
        duration: str = "DAY",
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Place a new order with TD Ameritrade"""
        if not self._ensure_token_valid():
            return {"error": "Authentication failed"}
        
        try:
            self._throttle_request()
            
            # Build order payload
            payload = {
                "orderType": order_type,
                "session": session,
                "duration": duration,
                "orderStrategyType": "SINGLE",
                "orderLegCollection": [
                    {
                        "instruction": instruction,
                        "quantity": quantity,
                        "instrument": {
                            "symbol": symbol,
                            "assetType": "EQUITY"
                        }
                    }
                ]
            }
            
            # Add price for limit orders
            if order_type == "LIMIT" and price is not None:
                payload["price"] = price
            
            # Add stop price for stop orders
            if order_type in ["STOP", "STOP_LIMIT"] and stop_price is not None:
                payload["stopPrice"] = stop_price
                
                # For STOP_LIMIT orders, we need both prices
                if order_type == "STOP_LIMIT" and price is not None:
                    payload["price"] = price
            
            response = self.session.post(
                f"{self.base_url}/accounts/{account_id}/orders",
                json=payload
            )
            response.raise_for_status()
            
            # TD Ameritrade returns 201 Created with no body on success
            if response.status_code == 201:
                order_id = response.headers.get("Location", "").split("/")[-1]
                logger.info(f"Order placed with TD Ameritrade: {order_id} for {symbol} {instruction} {quantity}")
                return {"orderId": order_id, "status": "PLACED"}
            
            return {"error": "Unknown error placing order"}
        except Exception as e:
            logger.error(f"Failed to place TD Ameritrade order: {str(e)}")
            return {"error": str(e)}
    
    def cancel_order(self, account_id: str, order_id: str) -> bool:
        """Cancel an existing order with TD Ameritrade"""
        if not self._ensure_token_valid():
            return False
        
        try:
            self._throttle_request()
            response = self.session.delete(
                f"{self.base_url}/accounts/{account_id}/orders/{order_id}"
            )
            response.raise_for_status()
            logger.info(f"Order cancelled with TD Ameritrade: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel TD Ameritrade order: {str(e)}")
            return False
    
    def get_market_data(self, symbol: str, period_type: str = "day", period: int = 10, 
                       frequency_type: str = "minute", frequency: int = 5) -> List[Dict[str, Any]]:
        """Get market data for a symbol from TD Ameritrade"""
        if not self._ensure_token_valid():
            return []
        
        try:
            self._throttle_request()
            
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
    
    def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get quote for a symbol from TD Ameritrade"""
        if not self._ensure_token_valid():
            return {}
        
        try:
            self._throttle_request()
            response = self.session.get(
                f"{self.base_url}/marketdata/{urllib.parse.quote(symbol)}/quotes"
            )
            response.raise_for_status()
            
            quotes = response.json()
            return quotes.get(symbol, {})
        except Exception as e:
            logger.error(f"Failed to get TD Ameritrade quote: {str(e)}")
            return {}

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
