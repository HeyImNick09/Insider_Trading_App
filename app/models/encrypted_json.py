"""
Encrypted JSON field type for SQLAlchemy
"""
import json
from typing import Any, Dict, Optional, Type, TypeVar, cast

from sqlalchemy import TypeDecorator, JSON
from sqlalchemy.engine.interfaces import Dialect

from app.core.security.encryption import encryption_service

T = TypeVar('T')


class EncryptedJSON(TypeDecorator):
    """
    Custom SQLAlchemy type that encrypts JSON data before storing in the database
    and decrypts it when loading from the database.
    """
    impl = JSON
    cache_ok = True

    def process_bind_param(self, value: Optional[Dict[str, Any]], dialect: Dialect) -> Optional[Dict[str, Any]]:
        """
        Encrypt the value before storing in the database
        """
        if value is None:
            return None
        
        # Convert to JSON string and encrypt
        encrypted_value = encryption_service.encrypt(value)
        
        # Return as a dictionary with the encrypted value
        return {"encrypted": encrypted_value}
    
    def process_result_value(self, value: Optional[Dict[str, Any]], dialect: Dialect) -> Optional[Dict[str, Any]]:
        """
        Decrypt the value when loading from the database
        """
        if value is None:
            return None
        
        # Check if the value is encrypted
        if isinstance(value, dict) and "encrypted" in value:
            # Decrypt the value
            decrypted_value = encryption_service.decrypt(value["encrypted"])
            
            # If the decrypted value is a string, try to parse it as JSON
            if isinstance(decrypted_value, str):
                try:
                    return json.loads(decrypted_value)
                except json.JSONDecodeError:
                    return decrypted_value
            
            return decrypted_value
        
        # If not encrypted, return as is
        return value
