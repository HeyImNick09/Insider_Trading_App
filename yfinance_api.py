"""
YFinance API Integration Module

This module provides integration with the YFinance API for market data.
"""
import logging
import time
import pandas as pd
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta

# Import the BrokerInterface
from broker_integration import BrokerInterface

# Try to import yfinance
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    logging.warning("YFinance package not found. Install with 'pip install yfinance'")

# Configure logging
logger = logging.getLogger("yfinance_api")

class YFinanceAPI(BrokerInterface):
    """YFinance API integration for market data"""
    
    def __init__(self):
        """Initialize YFinance API integration"""
        # YFinance doesn't require API keys, but we need to maintain the interface
        super().__init__("", "", "", False)
        self.rate_limit_delay = 0.5  # 500ms between requests to avoid rate limiting
        
        if not YFINANCE_AVAILABLE:
            logger.error("YFinance package not installed. Cannot use YFinance API.")
    
    def authenticate(self) -> bool:
        """Authenticate with YFinance API (no auth required)"""
        return YFINANCE_AVAILABLE
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information (not applicable for YFinance)
        YFinance is read-only market data, no account info
        """
        return {
            "status": "read_only",
            "account_type": "market_data_only",
            "provider": "YFinance",
            "capabilities": ["market_data", "company_info", "financials", "news"]
        }
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """
        Get current positions (not applicable for YFinance)
        YFinance is read-only market data, no positions
        """
        return []
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get orders (not applicable for YFinance)
        YFinance is read-only market data, no orders
        """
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
        """
        Place a new order (not applicable for YFinance)
        YFinance is read-only market data, no trading
        """
        return {"error": "YFinance is a read-only market data provider. Trading not supported."}
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an existing order (not applicable for YFinance)
        YFinance is read-only market data, no trading
        """
        return False
    
    def get_market_data(self, symbol: str, timeframe: str, limit: int) -> List[Dict[str, Any]]:
        """Get market data for a symbol from YFinance"""
        if not YFINANCE_AVAILABLE:
            logger.error("YFinance package not installed. Cannot get market data.")
            return []
        
        try:
            self._throttle_request()
            
            # Map timeframe to YFinance period and interval
            interval_map = {
                "1Min": "1m",
                "5Min": "5m",
                "15Min": "15m",
                "1H": "1h",
                "1D": "1d"
            }
            interval = interval_map.get(timeframe, "1d")
            
            # Determine period based on interval and limit
            if interval in ["1m", "5m", "15m"]:
                # For minute data, YFinance has limitations
                period = "7d"  # Max for minute data
            elif interval == "1h":
                period = "60d"
            else:
                period = "1y"
            
            # Get the data
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            # Convert to list of dictionaries
            result = []
            for index, row in df.iterrows():
                result.append({
                    "timestamp": int(index.timestamp() * 1000),
                    "datetime": index.strftime("%Y-%m-%d %H:%M:%S"),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                })
            
            # Limit results if needed
            if limit and limit < len(result):
                result = result[-limit:]
            
            return result
        except Exception as e:
            logger.error(f"Failed to get YFinance market data: {str(e)}")
            return []
    
    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """Get company information for a symbol"""
        if not YFINANCE_AVAILABLE:
            logger.error("YFinance package not installed. Cannot get company info.")
            return {}
        
        try:
            self._throttle_request()
            ticker = yf.Ticker(symbol)
            
            # Get company info
            info = ticker.info
            
            # Extract relevant fields
            result = {
                "symbol": symbol,
                "name": info.get("shortName", ""),
                "sector": info.get("sector", ""),
                "industry": info.get("industry", ""),
                "description": info.get("longBusinessSummary", ""),
                "website": info.get("website", ""),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "52_week_high": info.get("fiftyTwoWeekHigh", 0),
                "52_week_low": info.get("fiftyTwoWeekLow", 0),
                "avg_volume": info.get("averageVolume", 0),
                "exchange": info.get("exchange", ""),
                "currency": info.get("currency", "USD")
            }
            
            return result
        except Exception as e:
            logger.error(f"Failed to get YFinance company info: {str(e)}")
            return {}
    
    def get_financials(self, symbol: str) -> Dict[str, Any]:
        """Get financial data for a symbol"""
        if not YFINANCE_AVAILABLE:
            logger.error("YFinance package not installed. Cannot get financials.")
            return {}
        
        try:
            self._throttle_request()
            ticker = yf.Ticker(symbol)
            
            # Get financial data
            income_stmt = ticker.income_stmt
            balance_sheet = ticker.balance_sheet
            cash_flow = ticker.cashflow
            
            # Process and convert to dictionaries
            result = {
                "income_statement": self._process_financial_statement(income_stmt),
                "balance_sheet": self._process_financial_statement(balance_sheet),
                "cash_flow": self._process_financial_statement(cash_flow)
            }
            
            return result
        except Exception as e:
            logger.error(f"Failed to get YFinance financials: {str(e)}")
            return {}
    
    def get_news(self, symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get news for a symbol"""
        if not YFINANCE_AVAILABLE:
            logger.error("YFinance package not installed. Cannot get news.")
            return []
        
        try:
            self._throttle_request()
            ticker = yf.Ticker(symbol)
            
            # Get news
            news_items = ticker.news
            
            # Process and limit results
            result = []
            for item in news_items[:limit]:
                result.append({
                    "title": item.get("title", ""),
                    "publisher": item.get("publisher", ""),
                    "link": item.get("link", ""),
                    "published": datetime.fromtimestamp(item.get("providerPublishTime", 0)).strftime("%Y-%m-%d %H:%M:%S"),
                    "type": item.get("type", ""),
                    "thumbnail": item.get("thumbnail", {}).get("resolutions", [{}])[0].get("url", "")
                })
            
            return result
        except Exception as e:
            logger.error(f"Failed to get YFinance news: {str(e)}")
            return []
    
    def _process_financial_statement(self, statement) -> Dict[str, Any]:
        """Process a financial statement from YFinance"""
        if statement is None or statement.empty:
            return {}
        
        result = {}
        
        # Convert columns (dates) to strings
        for col in statement.columns:
            col_str = col.strftime("%Y-%m-%d") if hasattr(col, "strftime") else str(col)
            result[col_str] = {}
            
            # Add each row for this date
            for idx, value in statement[col].items():
                result[col_str][str(idx)] = float(value) if not pd.isna(value) else 0
        
        return result
