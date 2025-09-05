from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr

from app import crud, schemas
from app.api import deps
from app.core import security
from app.core.config import settings
from app.services.email_service import EmailService

router = APIRouter()


@router.post("/login", response_model=schemas.Token)
async def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(deps.get_db),
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = await crud.user.authenticate(
        db, email=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    elif not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "success": True,
        "token": {
            "access_token": security.create_access_token(
                user.id, expires_delta=access_token_expires
            ),
            "token_type": "bearer",
        },
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_active": user.is_active,
        },
    }


@router.post("/password-reset", status_code=status.HTTP_200_OK)
async def request_password_reset(
    email_in: schemas.PasswordResetRequest,
    db: AsyncSession = Depends(deps.get_db),
) -> Any:
    """
    Request a password reset token
    """
    user = await crud.user.get_by_email(db, email=email_in.email)
    
    # Always return success to prevent email enumeration attacks
    if not user or not user.is_active:
        return {"message": "If this email exists in our system, a password reset link has been sent."}
    
    # Generate password reset token
    password_reset_token = security.generate_password_reset_token(email_in.email)
    
    # Send password reset email
    await EmailService.send_password_reset_email(
        email_to=email_in.email,
        reset_token=password_reset_token
    )
    
    return {"message": "Password reset email sent successfully"}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    reset_data: schemas.PasswordReset,
    db: AsyncSession = Depends(deps.get_db),
) -> Any:
    """
    Reset password using token
    """
    email = security.verify_password_reset_token(reset_data.token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token",
        )
    
    user = await crud.user.get_by_email(db, email=email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    elif not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    
    # Update user password
    await crud.user.update_password(db, user=user, new_password=reset_data.new_password)
    
    return {"message": "Password updated successfully"}
