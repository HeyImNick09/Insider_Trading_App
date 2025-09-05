"""
Data processing pipeline for insider trading data.
Handles fetching, parsing, and storing Form 4 filings from the SEC API.
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.models.insider_trading import (
    Alert, Company, Filing, Insider, Sector, Transaction, TransactionCode
)
from app.services.sec_api import sec_api_service
from app.utils.db import get_db

logger = logging.getLogger(__name__)


class DataPipelineService:
    """
    Service for processing insider trading data from SEC Form 4 filings.
    """

    def __init__(self):
        """Initialize the data pipeline service."""
        self.sec_api = sec_api_service

    async def process_recent_filings(
        self,
        days: int = 7,
        limit: int = 100,
        db: Optional[AsyncSession] = None,
    ) -> Dict[str, int]:
        """
        Process recent Form 4 filings from the SEC EDGAR database.
        
        Args:
            days: Number of days to look back
            limit: Maximum number of filings to process
            db: Optional database session
            
        Returns:
            Dictionary with counts of processed items
        """
        start_date = datetime.now() - timedelta(days=days)
        end_date = datetime.now()
        
        # Get recent Form 4 filings
        filings = await self.sec_api.get_form4_filings(
            start_date=start_date,
            end_date=end_date,
            limit=limit,
        )
        
        # Process each filing
        stats = {
            "filings_processed": 0,
            "companies_created": 0,
            "insiders_created": 0,
            "transactions_created": 0,
            "alerts_created": 0,
        }
        
        async with get_db() as session:
            db_session = db or session
            
            for filing_data in filings:
                try:
                    # Get detailed filing information
                    details = await self.sec_api.get_form4_details(filing_data["accession_number"])
                    
                    # Process the filing
                    filing_stats = await self._process_filing(details, db_session)
                    
                    # Update statistics
                    stats["filings_processed"] += 1
                    stats["companies_created"] += filing_stats["company_created"]
                    stats["insiders_created"] += filing_stats["insider_created"]
                    stats["transactions_created"] += filing_stats["transactions_created"]
                    stats["alerts_created"] += filing_stats["alerts_created"]
                    
                except Exception as e:
                    logger.error(f"Error processing filing {filing_data['accession_number']}: {str(e)}")
                    continue
        
        return stats

    async def _process_filing(
        self,
        filing_data: Dict,
        db: AsyncSession,
    ) -> Dict[str, int]:
        """
        Process a single Form 4 filing.
        
        Args:
            filing_data: Filing data from SEC API
            db: Database session
            
        Returns:
            Statistics about processed items
        """
        stats = {
            "company_created": 0,
            "insider_created": 0,
            "transactions_created": 0,
            "alerts_created": 0,
        }
        
        # Check if filing already exists
        existing_filing = await db.execute(
            select(Filing).where(Filing.accession_number == filing_data["accession_number"])
        )
        if existing_filing.scalar_one_or_none():
            logger.info(f"Filing {filing_data['accession_number']} already exists, skipping")
            return stats
        
        # Get or create company
        company, company_created = await self._get_or_create_company(
            name=filing_data["company_name"],
            cik=filing_data["company_cik"],
            sector=filing_data["sector"],
            db=db,
        )
        stats["company_created"] = 1 if company_created else 0
        
        # Get or create insider
        insider, insider_created = await self._get_or_create_insider(
            name=filing_data["owner_name"],
            cik=filing_data["owner_cik"],
            title=filing_data["owner_title"],
            company_id=company.id,
            db=db,
        )
        stats["insider_created"] = 1 if insider_created else 0
        
        # Create filing
        filing = Filing(
            accession_number=filing_data["accession_number"],
            company_id=company.id,
            insider_id=insider.id,
            filing_date=datetime.strptime(filing_data["filing_date"], "%Y-%m-%d"),
            document_url=f"https://www.sec.gov/Archives/edgar/data/{filing_data['accession_number']}/{filing_data['accession_number']}.txt",
            source_type=filing_data["source_type"],
            processed=True,
        )
        db.add(filing)
        await db.flush()
        
        # Create transactions
        for transaction_data in filing_data["transactions"]:
            transaction = await self._create_transaction(
                filing_id=filing.id,
                transaction_data=transaction_data,
                db=db,
            )
            stats["transactions_created"] += 1
            
            # Check if transaction meets alert criteria
            if await self._should_create_alert(transaction):
                alert = Alert(
                    transaction_id=transaction.id,
                    alert_type="large_transaction",
                    threshold_value=100000.0,  # Default threshold
                )
                db.add(alert)
                stats["alerts_created"] += 1
        
        await db.commit()
        return stats

    async def _get_or_create_company(
        self,
        name: str,
        cik: str,
        sector: str,
        db: AsyncSession,
    ) -> Tuple[Company, bool]:
        """
        Get an existing company or create a new one.
        
        Args:
            name: Company name
            cik: Company CIK
            sector: Company sector
            db: Database session
            
        Returns:
            Tuple of (company, created) where created is a boolean
        """
        # Try to find existing company by CIK
        result = await db.execute(select(Company).where(Company.cik == cik))
        company = result.scalar_one_or_none()
        
        if company:
            return company, False
        
        # Create new company
        company = Company(
            name=name,
            cik=cik,
            sector=sector,
        )
        db.add(company)
        await db.flush()
        
        return company, True

    async def _get_or_create_insider(
        self,
        name: str,
        cik: Optional[str],
        title: Optional[str],
        company_id: int,
        db: AsyncSession,
    ) -> Tuple[Insider, bool]:
        """
        Get an existing insider or create a new one.
        
        Args:
            name: Insider name
            cik: Insider CIK
            title: Insider title
            company_id: Company ID
            db: Database session
            
        Returns:
            Tuple of (insider, created) where created is a boolean
        """
        # Try to find existing insider by name and company
        query = select(Insider).where(
            Insider.name == name,
            Insider.company_id == company_id,
        )
        
        if cik:
            query = query.where(Insider.cik == cik)
            
        result = await db.execute(query)
        insider = result.scalar_one_or_none()
        
        if insider:
            # Update title if it has changed
            if title and insider.title != title:
                insider.title = title
                await db.flush()
            return insider, False
        
        # Create new insider
        is_director = "director" in title.lower() if title else False
        is_officer = any(role in title.lower() for role in ["ceo", "cfo", "coo", "president", "officer"]) if title else False
        is_ten_percent_owner = "10%" in title.lower() if title else False
        
        insider = Insider(
            name=name,
            cik=cik,
            title=title,
            company_id=company_id,
            is_director=is_director,
            is_officer=is_officer,
            is_ten_percent_owner=is_ten_percent_owner,
            is_other=not (is_director or is_officer or is_ten_percent_owner),
        )
        db.add(insider)
        await db.flush()
        
        return insider, True

    async def _create_transaction(
        self,
        filing_id: int,
        transaction_data: Dict,
        db: AsyncSession,
    ) -> Transaction:
        """
        Create a new transaction.
        
        Args:
            filing_id: Filing ID
            transaction_data: Transaction data
            db: Database session
            
        Returns:
            Created transaction
        """
        # Parse transaction date
        transaction_date = None
        if "date" in transaction_data and transaction_data["date"]:
            try:
                transaction_date = datetime.strptime(transaction_data["date"], "%Y-%m-%d")
            except ValueError:
                logger.warning(f"Invalid transaction date format: {transaction_data['date']}")
        
        # Parse transaction code
        transaction_code = None
        if "code" in transaction_data and transaction_data["code"]:
            try:
                transaction_code = TransactionCode(transaction_data["code"])
            except ValueError:
                logger.warning(f"Invalid transaction code: {transaction_data['code']}")
        
        # Create transaction
        transaction = Transaction(
            filing_id=filing_id,
            security_title=transaction_data.get("security_title", "Common Stock"),
            transaction_date=transaction_date,
            transaction_code=transaction_code,
            shares=transaction_data.get("shares", 0),
            price_per_share=transaction_data.get("price_per_share", 0),
            total_value=transaction_data.get("total_value", 0),
            direct_or_indirect="D",  # Default to Direct
            shares_owned_following_transaction=0,  # This would be extracted from the filing
        )
        db.add(transaction)
        await db.flush()
        
        return transaction

    async def _should_create_alert(self, transaction: Transaction) -> bool:
        """
        Determine if an alert should be created for this transaction.
        
        Args:
            transaction: Transaction object
            
        Returns:
            True if an alert should be created, False otherwise
        """
        # Create alerts for large transactions (over $100,000)
        if transaction.total_value and transaction.total_value >= 100000:
            return True
            
        # Create alerts for CEO/CFO transactions
        filing = transaction.filing
        if filing and filing.insider and filing.insider.title:
            title = filing.insider.title.lower()
            if "ceo" in title or "chief executive" in title or "cfo" in title or "chief financial" in title:
                return True
                
        return False

    async def get_largest_trades_by_sector(
        self,
        days: int = 30,
        limit_per_sector: int = 3,
        db: Optional[AsyncSession] = None,
    ) -> Dict[str, List[Dict]]:
        """
        Get the largest trades by sector from the database.
        
        Args:
            days: Number of days to look back
            limit_per_sector: Number of top trades to return per sector
            db: Optional database session
            
        Returns:
            Dictionary mapping sectors to lists of largest trades
        """
        start_date = datetime.now() - timedelta(days=days)
        
        async with get_db() as session:
            db_session = db or session
            
            # Get all sectors
            sectors = [s.value for s in Sector]
            result = {}
            
            for sector in sectors:
                # Query for largest transactions in this sector
                query = (
                    select(Transaction)
                    .join(Filing, Transaction.filing_id == Filing.id)
                    .join(Company, Filing.company_id == Company.id)
                    .where(
                        Company.sector == sector,
                        Filing.filing_date >= start_date,
                    )
                    .order_by(Transaction.total_value.desc())
                    .limit(limit_per_sector)
                    .options(
                        selectinload(Transaction.filing)
                        .selectinload(Filing.company),
                        selectinload(Transaction.filing)
                        .selectinload(Filing.insider),
                    )
                )
                
                transactions = await db_session.execute(query)
                transactions = transactions.scalars().all()
                
                # Format results
                result[sector] = [
                    {
                        "company_name": t.filing.company.name,
                        "company_cik": t.filing.company.cik,
                        "owner_name": t.filing.insider.name,
                        "owner_title": t.filing.insider.title,
                        "security_title": t.security_title,
                        "transaction_date": t.transaction_date.strftime("%Y-%m-%d") if t.transaction_date else None,
                        "transaction_code": t.transaction_code.value if t.transaction_code else None,
                        "shares": t.shares,
                        "price_per_share": t.price_per_share,
                        "total_value": t.total_value,
                        "filing_date": t.filing.filing_date.strftime("%Y-%m-%d"),
                        "accession_number": t.filing.accession_number,
                    }
                    for t in transactions
                ]
            
            return result


# Create a singleton instance
data_pipeline_service = DataPipelineService()
