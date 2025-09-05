from typing import Any, Dict, Optional, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.db.models import User
from app.schemas.user import UserCreate, UserUpdate


async def get(db: AsyncSession, id: int) -> Optional[User]:
    """
    Get a user by ID
    """
    result = await db.execute(select(User).where(User.id == id))
    return result.scalars().first()


async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """
    Get a user by email
    """
    result = await db.execute(select(User).where(User.email == email))
    return result.scalars().first()


async def create(db: AsyncSession, obj_in: UserCreate) -> User:
    """
    Create a new user
    """
    db_obj = User(
        email=obj_in.email,
        hashed_password=get_password_hash(obj_in.password),
        first_name=obj_in.first_name,
        last_name=obj_in.last_name,
        is_active=True,
    )
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj


async def update(
    db: AsyncSession, db_obj: User, obj_in: Union[UserUpdate, Dict[str, Any]]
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
        
    for field, value in update_data.items():
        setattr(db_obj, field, value)
        
    await db.commit()
    await db.refresh(db_obj)
    return db_obj


async def authenticate(db: AsyncSession, email: str, password: str) -> Optional[User]:
    """
    Authenticate a user by email and password
    """
    user = await get_by_email(db, email=email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def is_active(user: User) -> bool:
    """
    Check if user is active
    """
    return user.is_active


async def update_password(db: AsyncSession, user: User, new_password: str) -> User:
    """
    Update user password
    """
    hashed_password = get_password_hash(new_password)
    user.hashed_password = hashed_password
    await db.commit()
    await db.refresh(user)
    return user
