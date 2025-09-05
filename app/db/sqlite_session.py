"""
SQLite database session management for local development and testing
"""
import os
import sqlite3
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Create Base class for SQLAlchemy models
Base = declarative_base()

# Get SQLite database URL from environment or use default
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./insider_trading.db")

# Create async engine for SQLite
engine = create_async_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Needed for SQLite
    echo=True,
    future=True,
)

# Create async session factory
async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
)


async def get_db() -> AsyncSession:
    """
    Dependency for getting async DB session
    """
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_db_and_tables():
    """
    Create database tables on application startup
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def init_db():
    """
    Initialize database with seed data
    """
    from app.models.user import User
    from app.core.security import get_password_hash
    from app.core.config import settings
    
    async with async_session() as session:
        # Check if admin user exists
        admin_exists = False
        try:
            # Create admin user if it doesn't exist
            if not admin_exists and settings.FIRST_SUPERUSER_EMAIL:
                admin_user = User(
                    email=settings.FIRST_SUPERUSER_EMAIL,
                    hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD or "admin"),
                    is_superuser=True,
                    is_active=True,
                    full_name="Administrator",
                )
                session.add(admin_user)
                await session.commit()
                print("Created admin user")
        except Exception as e:
            print(f"Error creating admin user: {e}")
            await session.rollback()
