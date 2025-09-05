"""
Standalone conftest.py that doesn't import SQLAlchemy
"""
import pytest
from httpx import AsyncClient
from fastapi import FastAPI

from tests.mocks.client import app, client, async_client

# Re-export fixtures
__all__ = ["app", "client", "async_client"]
