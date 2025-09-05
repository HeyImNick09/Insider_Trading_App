"""
Broker integration service
"""
from typing import Dict, Any, Optional, Type
import logging

from app.core.broker_integration.base import BrokerIntegrationBase
from app.core.security.encryption import encryption_service
from app.models.broker import BrokerType

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """
    Authentication error
    """
    pass


class ConnectionError(Exception):
    """
    Connection error
    """
    pass


class BrokerIntegrationService:
    """
    Broker integration service
    """
    
    def __init__(self):
        self.integrations: Dict[str, BrokerIntegrationBase] = {}
        self.factories: Dict[BrokerType, Type[BrokerIntegrationBase]] = {}
    
    def register_factory(
        self,
        broker_type: BrokerType,
        factory: Type[BrokerIntegrationBase]
    ) -> None:
        """
        Register broker integration factory
        
        Args:
            broker_type: Broker type
            factory: Broker integration factory
        """
        self.factories[broker_type] = factory
        logger.info(f"Registered broker integration factory for {broker_type}")
    
    async def create_integration(
        self,
        broker_connection_id: str,
        broker_type: BrokerType,
        credentials: Dict[str, Any],
        encrypted: bool = False
    ) -> BrokerIntegrationBase:
        """
        Create broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            broker_type: Broker type
            credentials: Broker credentials
            encrypted: Whether credentials are encrypted
            
        Returns:
            BrokerIntegrationBase: Broker integration
            
        Raises:
            ValueError: If broker type is not supported
        """
        if broker_type not in self.factories:
            raise ValueError(f"Unsupported broker type: {broker_type}")
        
        # Decrypt credentials if encrypted
        if encrypted:
            decrypted_credentials = {}
            for key, value in credentials.items():
                decrypted_credentials[key] = encryption_service.decrypt(value)
            credentials = decrypted_credentials
        
        # Create integration
        integration = self.factories[broker_type](
            broker_connection_id=broker_connection_id,
            credentials=credentials
        )
        
        # Store integration
        self.integrations[broker_connection_id] = integration
        
        return integration
    
    async def get_integration(
        self,
        broker_connection_id: str
    ) -> Optional[BrokerIntegrationBase]:
        """
        Get broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            Optional[BrokerIntegrationBase]: Broker integration or None if not found
        """
        return self.integrations.get(broker_connection_id)
    
    async def remove_integration(
        self,
        broker_connection_id: str
    ) -> bool:
        """
        Remove broker integration
        
        Args:
            broker_connection_id: Broker connection ID
            
        Returns:
            bool: True if removed, False if not found
        """
        if broker_connection_id in self.integrations:
            # Disconnect if connected
            integration = self.integrations[broker_connection_id]
            if await integration.is_connected():
                await integration.disconnect()
            
            # Remove integration
            del self.integrations[broker_connection_id]
            return True
        
        return False


# Create broker integration service singleton
broker_integration_service = BrokerIntegrationService()
