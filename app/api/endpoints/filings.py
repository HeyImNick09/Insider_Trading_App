"""
SEC Filings endpoints
"""
from typing import Any, List, Optional
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.schemas.trading import Filing, FilingCreate, FilingUpdate
from app.schemas.user import User
from app.services.filings import (
    create_filing, get_filing_by_id, get_filings,
    update_filing, delete_filing, fetch_latest_filings
)

router = APIRouter()


@router.get("/", response_model=List[Filing])
async def read_filings(
    skip: int = 0,
    limit: int = 100,
    company_id: Optional[int] = None,
    form_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    is_processed: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve filings with optional filters.
    """
    filings = await get_filings(
        db, 
        skip=skip, 
        limit=limit,
        company_id=company_id,
        form_type=form_type,
        start_date=start_date,
        end_date=end_date,
        is_processed=is_processed
    )
    return filings


@router.post("/", response_model=Filing)
async def create_new_filing(
    filing_in: FilingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Create new filing.
    """
    filing = await create_filing(db, filing_in=filing_in)
    return filing


@router.get("/fetch-latest", response_model=List[Filing])
async def fetch_latest(
    form_type: str = "4",
    days_back: int = 1,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Fetch latest filings from SEC EDGAR.
    """
    filings = await fetch_latest_filings(
        db, 
        form_type=form_type,
        days_back=days_back,
        limit=limit
    )
    return filings


@router.get("/{filing_id}", response_model=Filing)
async def read_filing(
    filing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get a specific filing by id.
    """
    filing = await get_filing_by_id(db, filing_id=filing_id)
    if not filing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Filing not found",
        )
    return filing


@router.put("/{filing_id}", response_model=Filing)
async def update_filing_by_id(
    filing_id: int,
    filing_in: FilingUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Update a filing.
    """
    filing = await get_filing_by_id(db, filing_id=filing_id)
    if not filing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Filing not found",
        )
    filing = await update_filing(db, filing_id=filing_id, filing_in=filing_in)
    return filing


@router.delete("/{filing_id}", response_model=Filing)
async def delete_filing_by_id(
    filing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Delete a filing.
    """
    filing = await get_filing_by_id(db, filing_id=filing_id)
    if not filing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Filing not found",
        )
    filing = await delete_filing(db, filing_id=filing_id)
    return filing
