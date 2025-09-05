"""
User management API endpoints with role-based access control
"""
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_201_CREATED, HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN

from app.api.deps import get_db
from app.middleware.auth import (
    get_current_user,
    get_current_active_superuser,
    has_permission,
    has_role,
)
from app.models.user import User, UserRole, Permission
from app.schemas.user import (
    User as UserSchema,
    UserCreate,
    UserUpdate,
    UserWithPermissions,
    APIKeyCreate,
    APIKeyResponse,
    RolePermissionUpdate,
    UserPermissionCheck,
)
from app.crud.crud_user import user as crud_user

router = APIRouter()


@router.get("/", response_model=List[UserSchema])
async def read_users(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Retrieve users with pagination.
    
    Requires MANAGE_USERS permission.
    """
    users = await crud_user.get_multi(db, skip=skip, limit=limit)
    return users


@router.post("/", response_model=UserSchema, status_code=HTTP_201_CREATED)
async def create_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: UserCreate,
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Create new user.
    
    Requires MANAGE_USERS permission.
    Only superusers can create admin users.
    """
    # Check if user already exists
    user = await crud_user.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists.",
        )
        
    # Only superusers can create admin users
    if user_in.role == UserRole.ADMIN and not current_user.is_superuser:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Only superusers can create admin users.",
        )
        
    user = await crud_user.create(db, obj_in=user_in)
    return user


@router.get("/me", response_model=UserWithPermissions)
async def read_user_me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get current user with permissions.
    """
    # Get user permissions based on role
    from app.models.user import DEFAULT_ROLE_PERMISSIONS
    
    permissions = DEFAULT_ROLE_PERMISSIONS.get(current_user.role, [])
    
    # Convert SQLAlchemy model to Pydantic schema
    user_dict = {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_active": current_user.is_active,
        "is_superuser": current_user.is_superuser,
        "role": current_user.role,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at,
        "last_login_at": current_user.last_login_at,
        "permissions": permissions,
    }
    
    return user_dict


@router.get("/{user_id}", response_model=UserSchema)
async def read_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Get a specific user by id.
    
    Requires MANAGE_USERS permission.
    """
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@router.put("/{user_id}", response_model=UserSchema)
async def update_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    user_in: UserUpdate,
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Update a user.
    
    Requires MANAGE_USERS permission.
    Only superusers can update user roles to admin.
    """
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
        
    # Only superusers can update user roles to admin
    if user_in.role == UserRole.ADMIN and not current_user.is_superuser:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Only superusers can update user roles to admin.",
        )
        
    user = await crud_user.update(db, db_obj=user, obj_in=user_in)
    return user


@router.delete("/{user_id}", response_model=UserSchema)
async def delete_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Delete a user.
    
    Requires MANAGE_USERS permission.
    Only superusers can delete admin users.
    """
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
        
    # Only superusers can delete admin users
    if user.role == UserRole.ADMIN and not current_user.is_superuser:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Only superusers can delete admin users.",
        )
        
    # Prevent self-deletion
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Users cannot delete themselves.",
        )
        
    user = await crud_user.delete(db, id=user_id)
    return user


@router.post("/api-key", response_model=APIKeyResponse)
async def create_api_key(
    *,
    db: AsyncSession = Depends(get_db),
    api_key_in: APIKeyCreate,
    current_user: User = Depends(has_permission(Permission.MANAGE_API_KEYS)),
):
    """
    Create a new API key for a user.
    
    Requires MANAGE_API_KEYS permission.
    """
    # Check if user exists
    user = await crud_user.get(db, id=api_key_in.user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
        
    # Generate API key
    api_key = await crud_user.generate_api_key(
        db, user_id=api_key_in.user_id, expires_days=api_key_in.expires_in_days
    )
    
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Failed to generate API key",
        )
        
    return {
        "api_key": api_key,
        "user_id": user.id,
        "expires_at": user.api_key_expires_at,
    }


@router.delete("/api-key/{user_id}")
async def revoke_api_key(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(has_permission(Permission.MANAGE_API_KEYS)),
):
    """
    Revoke a user's API key.
    
    Requires MANAGE_API_KEYS permission.
    """
    # Check if user exists
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
        
    # Revoke API key
    success = await crud_user.revoke_api_key(db, user_id=user_id)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Failed to revoke API key",
        )
        
    return {"message": "API key revoked successfully"}


@router.get("/check-permission/{user_id}", response_model=UserPermissionCheck)
async def check_user_permission(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    permission: Permission,
    current_user: User = Depends(has_permission(Permission.MANAGE_USERS)),
):
    """
    Check if a user has a specific permission.
    
    Requires MANAGE_USERS permission.
    """
    # Check if user exists
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="User not found",
        )
        
    # Check permission
    has_permission = await crud_user.has_permission(user, permission)
    
    return {
        "user_id": user.id,
        "permission": permission,
        "has_permission": has_permission,
    }
