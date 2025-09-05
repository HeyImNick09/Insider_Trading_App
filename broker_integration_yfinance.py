"""
YFinance API Integration for Insider Trading Application
Provides market data access through Yahoo Finance API
"""
import logging
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

# Import the base broker interface
from broker_integration import BrokerInterface

# Configure logging
logger = logging.getLogger("broker_integration")

class YFinanceAPI(BrokerInterface):
    """Yahoo Finance API integration for market data"""
    
    def __init__(self, api_key: str = "", api_secret: str = "", sandbox_mode: bool = True):
        """
        Initialize YFinance API integration
        Note: YFinance doesn't require API keys, but we keep the parameters for interface consistency
        """
        super().__init__(api_key, api_secret, "", sandbox_mode)
        self.last_request_time = 0
        self.rate_limit_delay = 0.5  # 500ms between requests to avoid rate limiting
        
        # Import yfinance here to allow for dependency injection in tests
        try:
            import yfinance as yf
            self.yf = yf
            self.available = True
        except ImportError:
            logger.error("yfinance package not installed. Please install with 'pip install yfinance'")
            self.available = False
    
    def authenticate(self) -> bool:
        """
        YFinance doesn't require authentication
        This method is implemented for interface consistency
        """
        return self.available
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        YFinance doesn't provide account info (read-only data source)
        This method is implemented for interface consistency
        """
        return {
            "message": "YFinance is a read-only data source and doesn't provide account information",
            "data_provider": "Yahoo Finance",
            "capabilities": ["market_data", "historical_data", "company_info"]
        }
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """
        YFinance doesn't provide position info (read-only data source)
        This method is implemented for interface consistency
        """
        return []
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        YFinance doesn't provide order info (read-only data source)
        This method is implemented for interface consistency
        """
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
        """
        YFinance doesn't support order placement (read-only data source)
        This method is implemented for interface consistency
        """
        return {
            "error": "YFinance is a read-only data source and doesn't support order placement",
            "message": "Please use a real broker API for order placement"
        }
    
    def cancel_order(self, order_id: str) -> bool:
        """
        YFinance doesn't support order cancellation (read-only data source)
        This method is implemented for interface consistency
        """
        return False
    
    def get_market_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get market data for a symbol from Yahoo Finance"""
        if not self.available:
            return [{"error": "yfinance package not installed"}]
        
        try:
            self._throttle_request()
            
            # Map timeframe to yfinance interval
            interval_map = {
                "1Min": "1m",
                "5Min": "5m",
                "15Min": "15m",
                "30Min": "30m",
                "1H": "1h",
                "1D": "1d",
                "5D": "5d",
                "1W": "1wk",
                "1M": "1mo",
                "3M": "3mo"
            }
            
            interval = interval_map.get(timeframe, "1d")
            
            # Calculate period based on interval and limit
            if interval in ["1m", "5m", "15m", "30m"]:
                # For intraday data, Yahoo only provides 7 days of 1m data
                period = "7d"
            elif interval == "1h":
                period = "60d"
            else:
                # For daily data and above, we can go back further
                period = f"{limit}d" if limit <= 365 else "max"
            
            # Get ticker data
            ticker = self.yf.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)
            
            # Convert to list of dictionaries
            result = []
            for date, row in hist.iterrows():
                result.append({
                    "timestamp": int(date.timestamp()),
                    "datetime": date.strftime("%Y-%m-%d %H:%M:%S"),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                })
            
            # Limit results if needed
            return result[-limit:] if len(result) > limit else result
            
        except Exception as e:
            logger.error(f"Failed to get Yahoo Finance market data: {str(e)}")
            return [{"error": str(e)}]
    
    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """Get company information from Yahoo Finance"""
        if not self.available:
            return {"error": "yfinance package not installed"}
        
        try:
            self._throttle_request()
            
            ticker = self.yf.Ticker(symbol)
            
            # Get basic info
            info = ticker.info
            
            # Extract relevant information
            company_info = {
                "symbol": symbol,
                "name": info.get("shortName", ""),
                "industry": info.get("industry", ""),
                "sector": info.get("sector", ""),
                "description": info.get("longBusinessSummary", ""),
                "website": info.get("website", ""),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "52_week_high": info.get("fiftyTwoWeekHigh", 0),
                "52_week_low": info.get("fiftyTwoWeekLow", 0),
                "avg_volume": info.get("averageVolume", 0),
                "current_price": info.get("currentPrice", 0),
                "target_price": info.get("targetMeanPrice", 0)
            }
            
            return company_info
            
        except Exception as e:
            logger.error(f"Failed to get Yahoo Finance company info: {str(e)}")
            return {"error": str(e)}
    
    def get_financial_data(self, symbol: str) -> Dict[str, Any]:
        """Get financial data from Yahoo Finance"""
        if not self.available:
            return {"error": "yfinance package not installed"}
        
        try:
            self._throttle_request()
            
            ticker = self.yf.Ticker(symbol)
            
            # Get financial data
            financials = {
                "income_statement": ticker.income_stmt.to_dict(),
                "balance_sheet": ticker.balance_sheet.to_dict(),
                "cash_flow": ticker.cashflow.to_dict()
            }
            
            # Convert complex objects to serializable format
            result = {}
            for statement_type, data in financials.items():
                result[statement_type] = {}
                for date, values in data.items():
                    date_str = date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date)
                    result[statement_type][date_str] = {}
                    for metric, value in values.items():
                        metric_name = str(metric)
                        result[statement_type][date_str][metric_name] = float(value) if value and not isinstance(value, str) else value
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get Yahoo Finance financial data: {str(e)}")
            return {"error": str(e)}
    
    def get_news(self, symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent news for a symbol from Yahoo Finance"""
        if not self.available:
            return [{"error": "yfinance package not installed"}]
        
        try:
            self._throttle_request()
            
            ticker = self.yf.Ticker(symbol)
            news = ticker.news
            
            # Limit and format news
            result = []
            for item in news[:limit]:
                result.append({
                    "title": item.get("title", ""),
                    "publisher": item.get("publisher", ""),
                    "link": item.get("link", ""),
                    "publish_time": datetime.fromtimestamp(item.get("providerPublishTime", 0)).strftime("%Y-%m-%d %H:%M:%S"),
                    "type": item.get("type", ""),
                    "thumbnail": item.get("thumbnail", {}).get("resolutions", [{}])[0].get("url", "") if "thumbnail" in item else ""
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get Yahoo Finance news: {str(e)}")
            return [{"error": str(e)}]
