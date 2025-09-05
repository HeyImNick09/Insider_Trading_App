"""
Market data providers initialization
"""
from app.core.market_data_service import market_data_service
from app.core.market_data_providers.alpaca import create_alpaca_provider
from app.models.market_data import DataSourceType


# Register provider factories
market_data_service.register_provider_factory(DataSourceType.ALPACA, create_alpaca_provider)

# Add more provider factories here as they are implemented
