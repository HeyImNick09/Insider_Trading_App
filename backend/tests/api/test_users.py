import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.core.security import verify_password


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, token_headers, test_user):
    """Test getting current user info"""
    response = await client.get("/api/v1/users/me", headers=token_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["email"] == test_user["email"]
    assert data["first_name"] == test_user["first_name"]
    assert data["last_name"] == test_user["last_name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_update_current_user(client: AsyncClient, token_headers, db: AsyncSession):
    """Test updating current user info"""
    update_data = {
        "first_name": "Updated",
        "last_name": "User"
    }
    
    response = await client.put("/api/v1/users/me", json=update_data, headers=token_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["first_name"] == update_data["first_name"]
    assert data["last_name"] == update_data["last_name"]


@pytest.mark.asyncio
async def test_create_user(client: AsyncClient):
    """Test user registration"""
    user_data = {
        "email": "newuser@example.com",
        "password": "password123",
        "first_name": "New",
        "last_name": "User"
    }
    
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["first_name"] == user_data["first_name"]
    assert data["last_name"] == user_data["last_name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_create_user_existing_email(client: AsyncClient, test_user):
    """Test user registration with existing email"""
    user_data = {
        "email": test_user["email"],  # Already exists
        "password": "password123",
        "first_name": "Another",
        "last_name": "User"
    }
    
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


@pytest.mark.asyncio
async def test_change_password(client: AsyncClient, token_headers, db: AsyncSession, test_user):
    """Test changing user password"""
    password_data = {
        "current_password": test_user["password"],
        "new_password": "newpassword123"
    }
    
    response = await client.post(
        "/api/v1/users/me/password", 
        json=password_data, 
        headers=token_headers
    )
    assert response.status_code == 200
    
    # Verify password was actually changed in the database
    user = await crud.user.get_by_email(db, email=test_user["email"])
    assert verify_password(password_data["new_password"], user.hashed_password)


@pytest.mark.asyncio
async def test_change_password_incorrect_current(client: AsyncClient, token_headers):
    """Test changing password with incorrect current password"""
    password_data = {
        "current_password": "wrong_password",
        "new_password": "newpassword123"
    }
    
    response = await client.post(
        "/api/v1/users/me/password", 
        json=password_data, 
        headers=token_headers
    )
    assert response.status_code == 400
    assert "Incorrect current password" in response.json()["detail"]
