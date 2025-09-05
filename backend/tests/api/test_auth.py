import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_password


@pytest.mark.asyncio
async def test_login(client: AsyncClient, test_user):
    """Test user login"""
    login_data = {
        "username": test_user["email"],
        "password": test_user["password"],
    }
    
    response = await client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "token" in data
    assert data["token"]["token_type"] == "bearer"
    assert "access_token" in data["token"]
    assert "user" in data
    assert data["user"]["email"] == test_user["email"]


@pytest.mark.asyncio
async def test_login_incorrect_password(client: AsyncClient, test_user):
    """Test login with incorrect password"""
    login_data = {
        "username": test_user["email"],
        "password": "wrong_password",
    }
    
    response = await client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Test login with nonexistent user"""
    login_data = {
        "username": "nonexistent@example.com",
        "password": "password123",
    }
    
    response = await client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.asyncio
async def test_password_reset_request(client: AsyncClient, test_user):
    """Test password reset request"""
    reset_data = {
        "email": test_user["email"]
    }
    
    response = await client.post("/api/v1/auth/password-reset", json=reset_data)
    assert response.status_code == 200
    assert "message" in response.json()


@pytest.mark.asyncio
async def test_password_reset_nonexistent_user(client: AsyncClient):
    """Test password reset request for nonexistent user"""
    reset_data = {
        "email": "nonexistent@example.com"
    }
    
    response = await client.post("/api/v1/auth/password-reset", json=reset_data)
    assert response.status_code == 200
    assert "message" in response.json()
    # Should still return 200 to prevent email enumeration attacks


@pytest.mark.asyncio
async def test_reset_password_invalid_token(client: AsyncClient):
    """Test reset password with invalid token"""
    reset_data = {
        "token": "invalid_token",
        "new_password": "new_password123"
    }
    
    response = await client.post("/api/v1/auth/reset-password", json=reset_data)
    assert response.status_code == 400
    assert "Invalid or expired token" in response.json()["detail"]
