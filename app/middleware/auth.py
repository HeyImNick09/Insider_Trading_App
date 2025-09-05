"""
Authentication and authorization middleware for role-based access control
"""
from typing import Optional, Callable, List

from fastapi import Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN
from jose import jwt, JWTError

from app.core.config import settings
from app.models.user import User, Permission, UserRole
from app.api.deps import get_db
from app.crud.crud_user import user as crud_user

# OAuth2 scheme for token-based authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

# API key scheme for API authentication
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_current_user(
    db=Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    """
    Get the current authenticated user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode JWT token
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id: Optional[int] = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Get user from database
    user = await crud_user.get(db, id=user_id)
    if user is None:
        raise credentials_exception
        
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    return user


async def get_current_active_superuser(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get the current authenticated superuser
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    return current_user


async def get_user_by_api_key(
    db=Depends(get_db),
    api_key: str = Security(api_key_header),
) -> Optional[User]:
    """
    Get user by API key
    """
    if not api_key:
        return None
        
    user = await crud_user.get_by_api_key(db, api_key=api_key)
    if not user or not user.has_api_access():
        return None
        
    return user


def has_permission(required_permission: Permission):
    """
    Dependency to check if user has a specific permission
    """
    async def _has_permission(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.has_permission(required_permission):
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail=f"Not enough permissions. Required: {required_permission}",
            )
        return current_user
    return _has_permission


def has_role(required_role: UserRole):
    """
    Dependency to check if user has a specific role
    """
    async def _has_role(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.has_role(required_role):
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail=f"Not enough permissions. Required role: {required_role}",
            )
        return current_user
    return _has_role


def has_any_role(required_roles: List[UserRole]):
    """
    Dependency to check if user has any of the specified roles
    """
    async def _has_any_role(current_user: User = Depends(get_current_user)) -> User:
        if current_user.is_superuser:
            return current_user
            
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail=f"Not enough permissions. Required roles: {', '.join(required_roles)}",
            )
        return current_user
    return _has_any_role


def get_auth_backend():
    """
    Get authentication backend based on request
    """
    async def _get_auth_backend(
        token_user: Optional[User] = Depends(get_current_user),
        api_key_user: Optional[User] = Depends(get_user_by_api_key),
    ) -> User:
        # Prefer token authentication
        if token_user:
            return token_user
            
        # Fall back to API key authentication
        if api_key_user:
            return api_key_user
            
        # No authentication provided
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _get_auth_backend
