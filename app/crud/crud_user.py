"""
CRUD operations for user management with role-based access control
"""
import secrets
from typing import Any, Dict, Optional, Union, List
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete

from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole, Permission
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser:
    """
    CRUD operations for user management
    """
    
    async def get(self, db: AsyncSession, id: int) -> Optional[User]:
        """
        Get user by ID
        """
        result = await db.execute(select(User).filter(User.id == id))
        return result.scalars().first()
        
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """
        Get user by email
        """
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalars().first()
        
    async def get_by_api_key(self, db: AsyncSession, api_key: str) -> Optional[User]:
        """
        Get user by API key
        """
        result = await db.execute(select(User).filter(User.api_key == api_key))
        return result.scalars().first()
        
    async def get_multi(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> List[User]:
        """
        Get multiple users with pagination
        """
        result = await db.execute(select(User).offset(skip).limit(limit))
        return result.scalars().all()
        
    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """
        Create a new user
        """
        db_obj = User(
            email=obj_in.email,
            hashed_password=get_password_hash(obj_in.password),
            full_name=obj_in.full_name,
            role=obj_in.role,
            is_active=obj_in.is_active,
            is_superuser=False,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
        
    async def update(
        self, db: AsyncSession, *, db_obj: User, obj_in: Union[UserUpdate, Dict[str, Any]]
    ) -> User:
        """
        Update a user
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
            
        if "password" in update_data:
            hashed_password = get_password_hash(update_data["password"])
            del update_data["password"]
            update_data["hashed_password"] = hashed_password
            
        for field in update_data:
            if hasattr(db_obj, field):
                setattr(db_obj, field, update_data[field])
                
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
        
    async def delete(self, db: AsyncSession, *, id: int) -> Optional[User]:
        """
        Delete a user
        """
        user = await self.get(db, id=id)
        if not user:
            return None
            
        await db.delete(user)
        await db.commit()
        return user
        
    async def authenticate(
        self, db: AsyncSession, *, email: str, password: str
    ) -> Optional[User]:
        """
        Authenticate a user
        """
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
        
    async def is_active(self, user: User) -> bool:
        """
        Check if user is active
        """
        return user.is_active
        
    async def is_superuser(self, user: User) -> bool:
        """
        Check if user is superuser
        """
        return user.is_superuser
        
    async def has_role(self, user: User, role: UserRole) -> bool:
        """
        Check if user has a specific role
        """
        return user.has_role(role)
        
    async def has_permission(self, user: User, permission: Permission) -> bool:
        """
        Check if user has a specific permission
        """
        return user.has_permission(permission)
        
    async def generate_api_key(
        self, db: AsyncSession, *, user_id: int, expires_days: int = 365
    ) -> Optional[str]:
        """
        Generate a new API key for a user
        """
        user = await self.get(db, id=user_id)
        if not user:
            return None
            
        # Generate a secure API key
        api_key = secrets.token_urlsafe(32)
        
        # Set expiration date
        expires_at = datetime.utcnow() + timedelta(days=expires_days)
        
        # Update user with new API key
        user.api_key = api_key
        user.api_key_expires_at = expires_at
        
        db.add(user)
        await db.commit()
        
        return api_key
        
    async def revoke_api_key(self, db: AsyncSession, *, user_id: int) -> bool:
        """
        Revoke a user's API key
        """
        user = await self.get(db, id=user_id)
        if not user:
            return False
            
        user.api_key = None
        user.api_key_expires_at = None
        
        db.add(user)
        await db.commit()
        
        return True
        
    async def update_last_login(self, db: AsyncSession, *, user_id: int) -> bool:
        """
        Update user's last login timestamp
        """
        user = await self.get(db, id=user_id)
        if not user:
            return False
            
        user.last_login_at = datetime.utcnow()
        
        db.add(user)
        await db.commit()
        
        return True


# Create a singleton instance
user = CRUDUser()
