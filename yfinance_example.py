"""
YFinance API Integration Example

This script demonstrates how to use the YFinance API integration
with the broker manager and how the failover mechanism works.
"""
import os
import logging
from typing import Dict, Any, List

# Import broker components
from broker_integration import BrokerInterface, AlpacaAPI, InteractiveBrokersAPI
from broker_integration_part2 import TDAmeritradeAPI
from broker_integration_yfinance import YFinanceAPI
from broker_manager_enhanced import EnhancedBrokerManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_broker_manager() -> EnhancedBrokerManager:
    """
    Set up the broker manager with YFinance as the primary market data source
    
    Returns:
        Configured EnhancedBrokerManager instance
    """
    # Create broker manager
    broker_manager = EnhancedBrokerManager()
    
    # Create YFinance API instance
    yfinance_api = YFinanceAPI()
    
    # Add YFinance to broker manager as the default market data source
    broker_manager.add_broker(
        name="yfinance",
        broker=yfinance_api,
        is_default_market_data=True,
        trading_priority=999,  # Very low priority for trading (not used)
        market_data_priority=10  # Highest priority for market data
    )
    
    # Optionally add other brokers if credentials are available
    try:
        # Alpaca
        alpaca_api_key = os.environ.get("ALPACA_API_KEY", "")
        alpaca_api_secret = os.environ.get("ALPACA_API_SECRET", "")
        
        if alpaca_api_key and alpaca_api_secret:
            alpaca = AlpacaAPI(alpaca_api_key, alpaca_api_secret, True)
            broker_manager.add_broker(
                name="alpaca",
                broker=alpaca,
                is_default=True,  # Default for trading
                trading_priority=10,  # Highest priority for trading
                market_data_priority=30  # Lower priority for market data
            )
    except Exception as e:
        logger.warning(f"Could not initialize Alpaca: {e}")
    
    return broker_manager

def get_market_data(broker_manager: EnhancedBrokerManager, symbol: str) -> List[Dict[str, Any]]:
    """
    Get market data for a symbol using the broker manager with failover
    
    Args:
        broker_manager: Configured broker manager
        symbol: Symbol to get data for
        
    Returns:
        Market data
    """
    logger.info(f"Getting market data for {symbol}")
    
    # This will try YFinance first due to its higher priority for market data
    market_data = broker_manager.get_market_data(
        symbol=symbol,
        timeframe="1D",
        limit=5
    )
    
    return market_data

def get_company_info(broker_manager: EnhancedBrokerManager, symbol: str) -> Dict[str, Any]:
    """
    Get company information for a symbol using the broker manager with failover
    
    Args:
        broker_manager: Configured broker manager
        symbol: Symbol to get company info for
        
    Returns:
        Company information
    """
    logger.info(f"Getting company info for {symbol}")
    
    # This will try YFinance first due to its higher priority for market data
    company_info = broker_manager.get_company_info(symbol)
    
    return company_info

def main():
    """Main function"""
    # Set up broker manager with YFinance
    broker_manager = setup_broker_manager()
    
    # Get broker status
    status = broker_manager.get_broker_status()
    logger.info("Broker status:")
    for name, info in status.items():
        logger.info(f"  {name}: {'Healthy' if info['healthy'] else 'Unhealthy'}")
    
    # Get market data for a few symbols
    symbols = ["AAPL", "MSFT", "GOOGL"]
    
    for symbol in symbols:
        # Get market data
        market_data = get_market_data(broker_manager, symbol)
        if market_data and len(market_data) > 0 and "error" not in market_data[0]:
            logger.info(f"Got {len(market_data)} market data points for {symbol}")
            logger.info(f"Latest data: {market_data[0]}")
        else:
            logger.error(f"Failed to get market data for {symbol}")
        
        # Get company info
        company_info = get_company_info(broker_manager, symbol)
        if company_info and "error" not in company_info:
            logger.info(f"Company name: {company_info.get('name')}")
            logger.info(f"Industry: {company_info.get('industry')}")
            logger.info(f"Market cap: {company_info.get('market_cap')}")
        else:
            logger.error(f"Failed to get company info for {symbol}")

if __name__ == "__main__":
    main()
