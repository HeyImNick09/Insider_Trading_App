"""
SQLite database session management for local development and testing (synchronous version)
"""
import os
import logging
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Base class for SQLAlchemy models
Base = declarative_base()

# Get SQLite database URL from environment or use default
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./insider_trading.db")

# Create engine for SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Needed for SQLite
    echo=True,
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    """
    Dependency for getting DB session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_db_and_tables():
    """
    Create database tables on application startup
    """
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")


def init_db():
    """
    Initialize database with seed data
    """
    try:
        from app.models.user import User
        from app.core.security import get_password_hash
        from app.core.config_sqlite import settings
        
        logger.info("Initializing database with seed data...")
        db = SessionLocal()
        try:
            # Check if admin user exists
            admin_exists = False
            
            # Create admin user if it doesn't exist
            if not admin_exists and settings.FIRST_SUPERUSER_EMAIL:
                admin_user = User(
                    email=settings.FIRST_SUPERUSER_EMAIL,
                    hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD or "admin"),
                    is_superuser=True,
                    is_active=True,
                    full_name="Administrator",
                )
                db.add(admin_user)
                db.commit()
                logger.info("Created admin user")
        except Exception as e:
            logger.error(f"Error creating admin user: {e}")
            db.rollback()
            raise
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        raise
