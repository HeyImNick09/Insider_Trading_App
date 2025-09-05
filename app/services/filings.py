"""
Filings service for handling SEC filings
"""
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
import httpx
from bs4 import BeautifulSoup

from app.db.models import Filing, Company
from app.schemas.trading import FilingCreate, FilingUpdate


async def get_filing_by_id(db: AsyncSession, filing_id: int) -> Optional[Filing]:
    """
    Get a filing by ID
    """
    result = await db.execute(select(Filing).where(Filing.id == filing_id))
    return result.scalars().first()


async def get_filing_by_accession(db: AsyncSession, accession_number: str) -> Optional[Filing]:
    """
    Get a filing by accession number
    """
    result = await db.execute(select(Filing).where(Filing.accession_number == accession_number))
    return result.scalars().first()


async def get_filings(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100,
    company_id: Optional[int] = None,
    form_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    is_processed: Optional[bool] = None
) -> List[Filing]:
    """
    Get multiple filings with filters and pagination
    """
    query = select(Filing)
    
    # Apply filters
    filters = []
    if company_id:
        filters.append(Filing.company_id == company_id)
    if form_type:
        filters.append(Filing.form_type == form_type)
    if start_date:
        filters.append(Filing.filing_date >= start_date)
    if end_date:
        filters.append(Filing.filing_date <= end_date)
    if is_processed is not None:
        filters.append(Filing.is_processed == is_processed)
    
    if filters:
        query = query.where(and_(*filters))
    
    # Apply sorting and pagination
    query = query.order_by(desc(Filing.filing_date)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def create_filing(db: AsyncSession, filing_in: FilingCreate) -> Filing:
    """
    Create a new filing
    """
    db_filing = Filing(
        accession_number=filing_in.accession_number,
        company_id=filing_in.company_id,
        filing_date=filing_in.filing_date,
        form_type=filing_in.form_type,
        url=filing_in.url,
        raw_content=filing_in.raw_content,
        is_processed=False
    )
    db.add(db_filing)
    await db.commit()
    await db.refresh(db_filing)
    return db_filing


async def update_filing(
    db: AsyncSession, filing_id: int, filing_in: FilingUpdate
) -> Optional[Filing]:
    """
    Update a filing
    """
    filing = await get_filing_by_id(db, filing_id)
    if not filing:
        return None
    
    update_data = filing_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(filing, field, value)
    
    await db.commit()
    await db.refresh(filing)
    return filing


async def delete_filing(db: AsyncSession, filing_id: int) -> Optional[Filing]:
    """
    Delete a filing
    """
    filing = await get_filing_by_id(db, filing_id)
    if not filing:
        return None
    
    await db.delete(filing)
    await db.commit()
    return filing


async def fetch_latest_filings(
    db: AsyncSession,
    form_type: str = "4",
    days_back: int = 1,
    limit: int = 100
) -> List[Filing]:
    """
    Fetch latest filings from SEC EDGAR
    """
    # This is a placeholder implementation
    # In a real application, this would use the edgartools library to fetch data from SEC EDGAR
    
    # For now, we'll return an empty list
    # In a real implementation, this would:
    # 1. Fetch the latest filings from SEC EDGAR
    # 2. Parse the filings to extract relevant information
    # 3. Create or update companies as needed
    # 4. Create filings in the database
    # 5. Return the created filings
    
    return []


async def download_filing_content(filing: Filing) -> Optional[str]:
    """
    Download the content of a filing from SEC EDGAR
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                filing.url,
                headers={
                    "User-Agent": "InsiderTradingApp research@example.com"
                }
            )
            response.raise_for_status()
            return response.text
    except Exception as e:
        # Log the error
        print(f"Error downloading filing {filing.accession_number}: {str(e)}")
        return None


async def parse_form4_filing(filing: Filing) -> Dict[str, Any]:
    """
    Parse a Form 4 filing to extract insider trades
    """
    # This is a placeholder implementation
    # In a real application, this would use beautifulsoup4 to parse the HTML content
    # and extract the relevant information from the Form 4 filing
    
    # For now, we'll return an empty dictionary
    # In a real implementation, this would return a dictionary with:
    # - insider information
    # - company information
    # - transaction information
    
    return {}
