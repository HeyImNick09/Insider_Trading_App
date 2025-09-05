"""
Example usage of the Enhanced Broker Manager with Failover Support
"""
import os
import logging
from typing import Dict, Any

# Import broker interfaces
from broker_integration import BrokerInterface, AlpacaAPI, InteractiveBrokersAPI
from broker_integration_part2 import TDAmeritradeAPI
from broker_integration_yfinance import YFinanceAPI
from broker_manager_enhanced import EnhancedBrokerManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_broker_manager() -> EnhancedBrokerManager:
    """
    Set up the enhanced broker manager with multiple brokers and failover support
    
    Returns:
        Configured EnhancedBrokerManager instance
    """
    # Create broker manager
    manager = EnhancedBrokerManager()
    
    # Create broker instances
    # Note: In production, you would get these credentials from environment variables or secure storage
    
    # Alpaca - Primary trading broker
    alpaca_api_key = os.environ.get("ALPACA_API_KEY", "")
    alpaca_api_secret = os.environ.get("ALPACA_API_SECRET", "")
    alpaca_sandbox = os.environ.get("ALPACA_SANDBOX", "true").lower() == "true"
    alpaca = AlpacaAPI(alpaca_api_key, alpaca_api_secret, alpaca_sandbox)
    
    # Interactive Brokers - Secondary trading broker
    ib_api_key = os.environ.get("IB_API_KEY", "")
    ib_api_secret = os.environ.get("IB_API_SECRET", "")
    ib_sandbox = os.environ.get("IB_SANDBOX", "true").lower() == "true"
    ib = InteractiveBrokersAPI(ib_api_key, ib_api_secret, ib_sandbox)
    
    # TD Ameritrade - Tertiary trading broker
    td_client_id = os.environ.get("TD_CLIENT_ID", "")
    td_refresh_token = os.environ.get("TD_REFRESH_TOKEN", "")
    td_sandbox = os.environ.get("TD_SANDBOX", "true").lower() == "true"
    td = TDAmeritradeAPI(td_client_id, td_refresh_token, td_sandbox)
    
    # YFinance - Primary market data source
    yfinance = YFinanceAPI()
    
    # Add brokers to manager with priorities
    # Lower number = higher priority
    
    # Add Alpaca as primary trading broker (priority 10)
    manager.add_broker(
        name="alpaca",
        broker=alpaca,
        is_default=True,
        trading_priority=10,
        market_data_priority=30  # Third choice for market data
    )
    
    # Add Interactive Brokers as secondary trading broker (priority 20)
    manager.add_broker(
        name="interactive_brokers",
        broker=ib,
        trading_priority=20,
        market_data_priority=40  # Fourth choice for market data
    )
    
    # Add TD Ameritrade as tertiary trading broker (priority 30)
    manager.add_broker(
        name="td_ameritrade",
        broker=td,
        trading_priority=30,
        market_data_priority=20  # Second choice for market data
    )
    
    # Add YFinance as primary market data source (priority 10)
    manager.add_broker(
        name="yfinance",
        broker=yfinance,
        is_default_market_data=True,
        trading_priority=999,  # Not used for trading (very low priority)
        market_data_priority=10  # First choice for market data
    )
    
    return manager

def demo_market_data_failover(manager: EnhancedBrokerManager):
    """
    Demonstrate market data failover
    
    Args:
        manager: Configured EnhancedBrokerManager instance
    """
    symbol = "AAPL"
    
    logger.info(f"Getting market data for {symbol} with automatic failover")
    
    # This will try YFinance first, then TD Ameritrade, then Alpaca, then IB
    market_data = manager.get_market_data(symbol=symbol, timeframe="1D", limit=5)
    
    if isinstance(market_data, list) and len(market_data) > 0 and "error" not in market_data[0]:
        logger.info(f"Successfully retrieved {len(market_data)} market data points")
        # Print the first data point
        logger.info(f"Latest data: {market_data[0]}")
    else:
        logger.error(f"Failed to get market data: {market_data}")

def demo_trading_failover(manager: EnhancedBrokerManager):
    """
    Demonstrate trading operation failover
    
    Args:
        manager: Configured EnhancedBrokerManager instance
    """
    # Get account info with failover
    logger.info("Getting account info with automatic failover")
    account_info = manager.get_account_info()
    logger.info(f"Account info: {account_info}")
    
    # Get positions with failover
    logger.info("Getting positions with automatic failover")
    positions = manager.get_positions()
    logger.info(f"Positions: {positions}")
    
    # Place a test order with failover
    # Note: This is just a demonstration, the order won't be executed in sandbox mode
    logger.info("Placing test order with automatic failover")
    order = manager.place_order(
        symbol="AAPL",
        qty=1,
        side="buy",
        order_type="market"
    )
    logger.info(f"Order result: {order}")

def main():
    """Main function to demonstrate broker failover"""
    # Set up broker manager
    manager = setup_broker_manager()
    
    # Get broker status
    status = manager.get_broker_status()
    logger.info(f"Broker status: {status}")
    
    # Demonstrate market data failover
    demo_market_data_failover(manager)
    
    # Demonstrate trading failover
    demo_trading_failover(manager)

if __name__ == "__main__":
    main()
