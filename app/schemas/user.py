"""
User schemas for authentication and user management
"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field

from app.schemas.base import BaseSchema
from app.models.user import UserRole, Permission


class UserBase(BaseSchema):
    """
    Base user schema with common fields
    """
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True
    role: UserRole = UserRole.BASIC


class UserCreate(UserBase):
    """
    Schema for creating a new user
    """
    password: str = Field(..., min_length=8)


class UserUpdate(BaseSchema):
    """
    Schema for updating an existing user
    """
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8)
    is_active: Optional[bool] = None
    role: Optional[UserRole] = None


class UserInDBBase(UserBase):
    """
    Base schema for user in database
    """
    id: int
    created_at: datetime
    updated_at: datetime
    is_superuser: bool = False


class User(UserInDBBase):
    """
    Schema for user response
    """
    pass


class UserInDB(UserInDBBase):
    """
    Schema for user in database with hashed password
    """
    hashed_password: str


class UserWithPermissions(User):
    """
    User schema with permissions
    """
    permissions: List[Permission] = []
    last_login_at: Optional[datetime] = None


class APIKeyCreate(BaseSchema):
    """
    Schema for creating a new API key
    """
    user_id: int
    expires_in_days: int = 365


class APIKeyResponse(BaseSchema):
    """
    Schema for API key response
    """
    api_key: str
    user_id: int
    expires_at: datetime


class RolePermissionUpdate(BaseSchema):
    """
    Schema for updating role permissions
    """
    role: UserRole
    permissions: List[Permission]


class UserPermissionCheck(BaseSchema):
    """
    Schema for checking user permissions
    """
    user_id: int
    permission: Permission
    has_permission: bool
