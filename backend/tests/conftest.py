import asyncio
import os
from typing import AsyncGenerator, Dict, Generator

import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.api import deps
from app.core.config import settings
from app.db.base import Base
from app.main import app as fastapi_app
from app.db.models import User
from app.core.security import get_password_hash

# Use an in-memory SQLite database for testing
TEST_SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    TEST_SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine, class_=AsyncSession
)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestingSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def db() -> AsyncGenerator[AsyncSession, None]:
    # Create the database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Use our override dependency
    fastapi_app.dependency_overrides[deps.get_db] = override_get_db

    # Return a session
    async with TestingSessionLocal() as session:
        yield session

    # Clean up
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def app() -> FastAPI:
    return fastapi_app


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
async def test_user(db: AsyncSession) -> Dict[str, str]:
    """
    Create a test user in the database
    """
    user_data = {
        "email": "test@example.com",
        "password": "password123",
        "first_name": "Test",
        "last_name": "User",
    }
    
    db_user = User(
        email=user_data["email"],
        hashed_password=get_password_hash(user_data["password"]),
        first_name=user_data["first_name"],
        last_name=user_data["last_name"],
        is_active=True,
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    user_data["id"] = db_user.id
    return user_data


@pytest_asyncio.fixture
async def token_headers(client: AsyncClient, test_user: Dict[str, str]) -> Dict[str, str]:
    """
    Get token headers for the test user
    """
    login_data = {
        "username": test_user["email"],
        "password": test_user["password"],
    }
    
    response = await client.post("/api/v1/auth/login", data=login_data)
    token = response.json()["token"]["access_token"]
    
    return {"Authorization": f"Bearer {token}"}
