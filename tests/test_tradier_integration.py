"""
Test script for Tradier broker integration
"""
import asyncio
import logging
from app.models.broker import BrokerType
from app.core.broker_integration import BrokerIntegrationFactory
from app.schemas.broker import TradierAuth

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_tradier_integration():
    """
    Test Tradier broker integration
    """
    logger.info("Testing Tradier broker integration")
    
    # Create test credentials
    credentials = {
        "api_key": "test_api_key",
        "account_id": "test_account_id",
        "sandbox": True
    }
    
    try:
        # Create integration
        logger.info("Creating Tradier broker integration")
        integration = BrokerIntegrationFactory.create_integration(
            broker_type=BrokerType.TRADIER,
            credentials=credentials
        )
        
        logger.info("Tradier broker integration created successfully")
        logger.info(f"Integration type: {type(integration).__name__}")
        
        # Verify integration attributes
        assert integration.api_key == "test_api_key"
        assert integration.account_id == "test_account_id"
        assert integration.sandbox is True
        assert integration.base_url == "https://sandbox.tradier.com/v1"
        
        logger.info("Tradier broker integration attributes verified")
        
        return True
    except Exception as e:
        logger.error(f"Error testing Tradier broker integration: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_tradier_integration())
    if result:
        logger.info("Tradier broker integration test passed")
    else:
        logger.error("Tradier broker integration test failed")
