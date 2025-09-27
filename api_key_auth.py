"""
API Key Authentication for testing purposes.

This module provides a simple API key authentication mechanism for testing the API endpoints.
"""
import os
from typing import Optional
from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader

# API key settings
API_KEY_NAME = "X-API-Key"
API_KEY = os.environ.get("TEST_API_KEY", "test_api_key")  # Default test API key

# API key header security scheme
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(api_key_header: str = Security(api_key_header)) -> str:
    """
    Validate API key from header.
    
    Args:
        api_key_header: API key from header
        
    Returns:
        API key if valid
        
    Raises:
        HTTPException: If API key is invalid
    """
    if api_key_header == API_KEY:
        return api_key_header
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API key",
        headers={"WWW-Authenticate": "API key"},
    )

# Mock user for testing
class MockUser:
    """Mock user for testing"""
    def __init__(self, username: str = "test_user", role: str = "trader"):
        self.username = username
        self.role = role
        self.disabled = False
        self.id = 1

# For testing purposes, we'll use this function to get a mock user
async def get_test_user(api_key: str = Security(get_api_key)) -> MockUser:
    """
    Get test user for API key authentication.
    
    Args:
        api_key: Validated API key
        
    Returns:
        MockUser: Mock user for testing
    """
    return MockUser()
