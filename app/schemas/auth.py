"""
Authentication schemas
"""
from typing import Optional

from pydantic import BaseModel, EmailStr

from app.schemas.base import BaseSchema, ResponseBase
from app.schemas.user import User


class Token(BaseSchema):
    """
    Schema for JWT token
    """
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseSchema):
    """
    Schema for JWT token payload
    """
    sub: Optional[int] = None
    exp: Optional[int] = None


class LoginRequest(BaseSchema):
    """
    Schema for login request
    """
    email: EmailStr
    password: str


class LoginResponse(ResponseBase):
    """
    Schema for login response
    """
    token: Token
    user: User


class PasswordResetRequest(BaseSchema):
    """
    Schema for password reset request
    """
    email: EmailStr


class PasswordResetConfirm(BaseSchema):
    """
    Schema for password reset confirmation
    """
    token: str
    new_password: str
