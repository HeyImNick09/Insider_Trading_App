"""
Simple example showing how to add YFinanceAPI to the broker manager
"""
from broker_integration_yfinance import YFinanceAPI
from broker_manager_enhanced import EnhancedBrokerManager

# Create a broker manager instance
broker_manager = EnhancedBrokerManager()

# Create YFinance API instance
yfinance_api = YFinanceAPI()

# Add YFinance to broker manager as the default market data source
broker_manager.add_broker(
    name="yfinance", 
    broker=yfinance_api, 
    is_default_market_data=True
)

# Verify the broker was added
status = broker_manager.get_broker_status()
print("Broker status:")
for name, info in status.items():
    print(f"  {name}: {'Healthy' if info['healthy'] else 'Unhealthy'}")

# Test getting market data
symbol = "AAPL"
print(f"\nGetting market data for {symbol}...")
market_data = broker_manager.get_market_data(symbol=symbol, timeframe="1D", limit=5)
print(f"Received {len(market_data)} data points")
print(f"Latest data: {market_data[0]}")

# Test getting company info
print(f"\nGetting company info for {symbol}...")
company_info = broker_manager.get_company_info(symbol)
print(f"Company name: {company_info.get('name')}")
print(f"Industry: {company_info.get('industry')}")
print(f"Market cap: {company_info.get('market_cap')}")
