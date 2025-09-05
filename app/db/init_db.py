"""
Database initialization script
"""
import asyncio
import logging
from typing import Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.models import User, Company, SectorEnum
from app.db.session import async_session, create_db_and_tables

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_initial_superuser(db: AsyncSession) -> None:
    """
    Create initial superuser if it doesn't exist
    """
    # Check if superuser already exists
    async with db.begin():
        result = await db.execute(
            "SELECT id FROM users WHERE email = :email",
            {"email": settings.FIRST_SUPERUSER_EMAIL}
        )
        user = result.first()
        
        if not user:
            logger.info("Creating initial superuser")
            await db.execute(
                """
                INSERT INTO users (email, hashed_password, full_name, is_active, is_superuser)
                VALUES (:email, :hashed_password, :full_name, :is_active, :is_superuser)
                """,
                {
                    "email": settings.FIRST_SUPERUSER_EMAIL,
                    "hashed_password": get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
                    "full_name": "Initial Admin",
                    "is_active": True,
                    "is_superuser": True
                }
            )
            logger.info("Initial superuser created")
        else:
            logger.info("Superuser already exists")


async def create_initial_companies(db: AsyncSession) -> None:
    """
    Create initial companies for target sectors
    """
    # Technology companies
    tech_companies = [
        {"cik": "0000320193", "ticker": "AAPL", "name": "Apple Inc.", "sector": SectorEnum.TECHNOLOGY},
        {"cik": "0001652044", "ticker": "GOOG", "name": "Alphabet Inc.", "sector": SectorEnum.TECHNOLOGY},
        {"cik": "0000789019", "ticker": "MSFT", "name": "Microsoft Corporation", "sector": SectorEnum.TECHNOLOGY},
        {"cik": "0001018724", "ticker": "AMZN", "name": "Amazon.com Inc.", "sector": SectorEnum.TECHNOLOGY},
        {"cik": "0001326801", "ticker": "META", "name": "Meta Platforms Inc.", "sector": SectorEnum.TECHNOLOGY},
    ]
    
    # Healthcare companies
    healthcare_companies = [
        {"cik": "0000078003", "ticker": "PFE", "name": "Pfizer Inc.", "sector": SectorEnum.HEALTHCARE},
        {"cik": "0000200406", "ticker": "JNJ", "name": "Johnson & Johnson", "sector": SectorEnum.HEALTHCARE},
        {"cik": "0001045810", "ticker": "ABBV", "name": "AbbVie Inc.", "sector": SectorEnum.HEALTHCARE},
        {"cik": "0000064803", "ticker": "MRK", "name": "Merck & Co. Inc.", "sector": SectorEnum.HEALTHCARE},
        {"cik": "0001800157", "ticker": "MRNA", "name": "Moderna Inc.", "sector": SectorEnum.HEALTHCARE},
    ]
    
    # Real Estate companies
    real_estate_companies = [
        {"cik": "0001467373", "ticker": "AMT", "name": "American Tower Corporation", "sector": SectorEnum.REAL_ESTATE},
        {"cik": "0001175591", "ticker": "EQIX", "name": "Equinix Inc.", "sector": SectorEnum.REAL_ESTATE},
        {"cik": "0001045609", "ticker": "PLD", "name": "Prologis Inc.", "sector": SectorEnum.REAL_ESTATE},
        {"cik": "0000765880", "ticker": "CBRE", "name": "CBRE Group Inc.", "sector": SectorEnum.REAL_ESTATE},
        {"cik": "0001564708", "ticker": "CCI", "name": "Crown Castle Inc.", "sector": SectorEnum.REAL_ESTATE},
    ]
    
    all_companies = tech_companies + healthcare_companies + real_estate_companies
    
    # Insert companies if they don't exist
    for company_data in all_companies:
        async with db.begin():
            result = await db.execute(
                "SELECT id FROM companies WHERE cik = :cik",
                {"cik": company_data["cik"]}
            )
            company = result.first()
            
            if not company:
                logger.info(f"Creating company: {company_data['name']}")
                await db.execute(
                    """
                    INSERT INTO companies (cik, ticker, name, sector)
                    VALUES (:cik, :ticker, :name, :sector)
                    """,
                    company_data
                )
                logger.info(f"Company created: {company_data['name']}")
            else:
                logger.info(f"Company already exists: {company_data['name']}")


async def init_db() -> None:
    """
    Initialize database with initial data
    """
    logger.info("Creating tables")
    await create_db_and_tables()
    logger.info("Tables created")
    
    async with async_session() as db:
        # Create initial superuser if FIRST_SUPERUSER_EMAIL is set
        if settings.FIRST_SUPERUSER_EMAIL and settings.FIRST_SUPERUSER_PASSWORD:
            await create_initial_superuser(db)
        
        # Create initial companies
        await create_initial_companies(db)
    
    logger.info("Database initialization completed")


if __name__ == "__main__":
    asyncio.run(init_db())
