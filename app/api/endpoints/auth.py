"""
Authentication endpoints
"""
from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.schemas.auth import Token, LoginRequest, LoginResponse
from app.schemas.user import User
from app.services.user import get_user_by_email, authenticate_user

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = await authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=str(user.id), expires_delta=access_token_expires
    )
    return LoginResponse(
        success=True,
        message="Login successful",
        token=Token(access_token=access_token),
        user=user
    )


@router.post("/login/access-token", response_model=Token)
async def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return Token(
        access_token=create_access_token(
            subject=str(user.id), expires_delta=access_token_expires
        )
    )


@router.post("/password-reset", response_model=dict)
async def request_password_reset(
    email: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Request a password reset for a user
    """
    user = await get_user_by_email(db, email)
    if user:
        # In a real app, send an email with a reset token
        # For now, we'll just return a success message
        pass
    return {"success": True, "message": "If the email exists, a password reset link has been sent"}


@router.post("/password-reset/confirm", response_model=dict)
async def confirm_password_reset(
    token: str,
    new_password: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Confirm a password reset for a user
    """
    # In a real app, verify the token and update the password
    # For now, we'll just return a success message
    return {"success": True, "message": "Password has been reset successfully"}
