"""
Encryption utilities for secure storage of sensitive data
"""
import base64
import json
import os
from typing import Any, Dict, Optional, Union

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from app.core.config import settings


class EncryptionService:
    """Service for encrypting and decrypting sensitive data"""
    
    def __init__(self, encryption_key: Optional[str] = None):
        """
        Initialize the encryption service with a key
        
        Args:
            encryption_key: The encryption key to use. If not provided, will use the key from settings
        """
        self.encryption_key = encryption_key or settings.ENCRYPTION_KEY
        self._fernet = self._create_fernet()
    
    def _create_fernet(self) -> Fernet:
        """
        Create a Fernet instance with the encryption key
        
        Returns:
            Fernet: A Fernet instance for encryption/decryption
        """
        # Use PBKDF2 to derive a key from the encryption key
        salt = settings.ENCRYPTION_SALT.encode()
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.encryption_key.encode()))
        return Fernet(key)
    
    def encrypt(self, data: Union[str, Dict[str, Any], bytes]) -> str:
        """
        Encrypt data
        
        Args:
            data: The data to encrypt (string, dict, or bytes)
            
        Returns:
            str: The encrypted data as a base64-encoded string
        """
        if isinstance(data, dict):
            data = json.dumps(data)
        
        if isinstance(data, str):
            data = data.encode()
        
        encrypted_data = self._fernet.encrypt(data)
        return base64.urlsafe_b64encode(encrypted_data).decode()
    
    def decrypt(self, encrypted_data: str) -> Union[str, Dict[str, Any]]:
        """
        Decrypt data
        
        Args:
            encrypted_data: The encrypted data as a base64-encoded string
            
        Returns:
            Union[str, Dict[str, Any]]: The decrypted data
        """
        try:
            # Decode the base64 string
            decoded_data = base64.urlsafe_b64decode(encrypted_data)
            
            # Decrypt the data
            decrypted_data = self._fernet.decrypt(decoded_data).decode()
            
            # Try to parse as JSON
            try:
                return json.loads(decrypted_data)
            except json.JSONDecodeError:
                return decrypted_data
                
        except Exception as e:
            raise ValueError(f"Failed to decrypt data: {str(e)}")


# Create a singleton instance
encryption_service = EncryptionService()
