"""
SEC API Service for fetching Form 4 filings data.
This module handles all interactions with the SEC EDGAR database.
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union

import aiohttp
import backoff
import requests
from bs4 import BeautifulSoup
from fastapi import HTTPException

from app.config import settings
from app.utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

# Rate limiter to respect SEC API guidelines (10 requests per second)
rate_limiter = RateLimiter(max_calls=10, period=1)


class SECAPIService:
    """Service for interacting with the SEC EDGAR database."""

    BASE_URL = "https://www.sec.gov/Archives/edgar"
    FORM4_ENDPOINT = "https://www.sec.gov/cgi-bin/browse-edgar"
    HEADERS = {
        "User-Agent": f"InsiderTradingApp {settings.APP_VERSION} ({settings.CONTACT_EMAIL})",
        "Accept-Encoding": "gzip, deflate",
        "Host": "www.sec.gov",
    }

    def __init__(self):
        """Initialize the SEC API service."""
        self.session = None

    async def initialize(self):
        """Initialize the aiohttp session."""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(headers=self.HEADERS)

    async def close(self):
        """Close the aiohttp session."""
        if self.session and not self.session.closed:
            await self.session.close()

    @backoff.on_exception(
        backoff.expo,
        (aiohttp.ClientError, asyncio.TimeoutError),
        max_tries=3,
        max_time=30,
    )
    async def _make_request(self, url: str, params: Optional[Dict] = None) -> str:
        """
        Make a rate-limited request to the SEC API.
        
        Args:
            url: The URL to request
            params: Optional query parameters
            
        Returns:
            The response text
            
        Raises:
            HTTPException: If the request fails
        """
        await self.initialize()
        await rate_limiter.acquire()
        
        try:
            async with self.session.get(url, params=params, timeout=30) as response:
                if response.status != 200:
                    logger.error(f"SEC API error: {response.status} - {await response.text()}")
                    raise HTTPException(
                        status_code=response.status,
                        detail=f"SEC API returned status code {response.status}",
                    )
                return await response.text()
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            logger.error(f"SEC API request failed: {str(e)}")
            raise

    async def get_form4_filings(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        cik: Optional[str] = None,
        company_name: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """
        Get Form 4 filings from the SEC EDGAR database.
        
        Args:
            start_date: Optional start date for filings
            end_date: Optional end date for filings
            cik: Optional Central Index Key (CIK) for a specific company
            company_name: Optional company name to search for
            limit: Maximum number of results to return
            
        Returns:
            List of Form 4 filings
        """
        # Default to last 30 days if no dates provided
        if not start_date:
            start_date = datetime.now() - timedelta(days=30)
        if not end_date:
            end_date = datetime.now()
            
        params = {
            "action": "getcompany",
            "owner": "include",
            "type": "4",  # Form 4
            "count": str(limit),
            "dateb": end_date.strftime("%Y%m%d"),
            "datea": start_date.strftime("%Y%m%d"),
        }
        
        if cik:
            params["CIK"] = cik
        elif company_name:
            params["company"] = company_name
            
        html = await self._make_request(self.FORM4_ENDPOINT, params)
        return self._parse_form4_search_results(html)
    
    def _parse_form4_search_results(self, html: str) -> List[Dict]:
        """
        Parse the HTML search results from SEC EDGAR.
        
        Args:
            html: HTML content from SEC EDGAR search
            
        Returns:
            List of Form 4 filing metadata
        """
        soup = BeautifulSoup(html, "html.parser")
        results = []
        
        # Find the table with search results
        table = soup.find("table", class_="tableFile2")
        if not table:
            return results
            
        rows = table.find_all("tr")
        for row in rows[1:]:  # Skip header row
            cols = row.find_all("td")
            if len(cols) < 5:
                continue
                
            filing_date = cols[3].text.strip()
            filing_link = cols[1].find("a")
            
            if not filing_link:
                continue
                
            # Extract document link
            doc_link = filing_link.get("href")
            if not doc_link.startswith("http"):
                doc_link = f"https://www.sec.gov{doc_link}"
                
            # Extract company name and CIK
            company_info = cols[1].text.strip()
            company_name = company_info
            cik = ""
            
            if "(" in company_info and ")" in company_info:
                company_name = company_info.split("(")[0].strip()
                cik = company_info.split("(")[1].split(")")[0].strip()
            
            results.append({
                "company_name": company_name,
                "cik": cik,
                "form_type": "4",
                "filing_date": filing_date,
                "link": doc_link,
                "accession_number": doc_link.split("/")[-1] if "/" in doc_link else "",
            })
            
        return results
    
    async def get_form4_details(self, accession_number: str) -> Dict:
        """
        Get detailed information from a specific Form 4 filing.
        
        Args:
            accession_number: The accession number of the filing
            
        Returns:
            Detailed Form 4 filing data
        """
        # Format the URL for the XML data
        url = f"{self.BASE_URL}/data/{accession_number}/xslF345X03/primary_doc.xml"
        
        try:
            xml_data = await self._make_request(url)
            return self._parse_form4_xml(xml_data, accession_number)
        except HTTPException:
            # If XML parsing fails, try to get the HTML version
            url = f"{self.BASE_URL}/data/{accession_number}/{accession_number}.txt"
            text_data = await self._make_request(url)
            return self._parse_form4_text(text_data, accession_number)
    
    def _parse_form4_xml(self, xml_data: str, accession_number: str) -> Dict:
        """
        Parse Form 4 XML data.
        
        Args:
            xml_data: XML content of the Form 4 filing
            accession_number: The accession number of the filing
            
        Returns:
            Parsed Form 4 data
        """
        soup = BeautifulSoup(xml_data, "xml")
        
        # Extract issuer (company) information
        issuer = soup.find("issuer")
        issuer_name = issuer.find("issuerName").text if issuer and issuer.find("issuerName") else ""
        issuer_cik = issuer.find("issuerCik").text if issuer and issuer.find("issuerCik") else ""
        
        # Extract reporting owner information
        owner = soup.find("reportingOwner")
        owner_name = ""
        owner_cik = ""
        owner_title = ""
        
        if owner:
            owner_info = owner.find("reportingOwnerId")
            if owner_info:
                owner_name = owner_info.find("rptOwnerName").text if owner_info.find("rptOwnerName") else ""
                owner_cik = owner_info.find("rptOwnerCik").text if owner_info.find("rptOwnerCik") else ""
            
            owner_relationship = owner.find("reportingOwnerRelationship")
            if owner_relationship and owner_relationship.find("officerTitle"):
                owner_title = owner_relationship.find("officerTitle").text
        
        # Extract transaction information
        transactions = []
        non_derivative_table = soup.find("nonDerivativeTable")
        
        if non_derivative_table:
            for transaction in non_derivative_table.find_all("nonDerivativeTransaction"):
                security_title = transaction.find("securityTitle").find("value").text if transaction.find("securityTitle") else ""
                
                transaction_date = ""
                transaction_code = ""
                transaction_shares = 0
                transaction_price = 0.0
                
                if transaction.find("transactionDate") and transaction.find("transactionDate").find("value"):
                    transaction_date = transaction.find("transactionDate").find("value").text
                
                if transaction.find("transactionCoding") and transaction.find("transactionCoding").find("transactionCode"):
                    transaction_code = transaction.find("transactionCoding").find("transactionCode").text
                
                if transaction.find("transactionAmounts"):
                    shares_elem = transaction.find("transactionAmounts").find("transactionShares")
                    price_elem = transaction.find("transactionAmounts").find("transactionPricePerShare")
                    
                    if shares_elem and shares_elem.find("value"):
                        transaction_shares = float(shares_elem.find("value").text)
                    
                    if price_elem and price_elem.find("value"):
                        transaction_price = float(price_elem.find("value").text)
                
                transactions.append({
                    "security_title": security_title,
                    "date": transaction_date,
                    "code": transaction_code,
                    "shares": transaction_shares,
                    "price_per_share": transaction_price,
                    "total_value": transaction_shares * transaction_price,
                })
        
        # Determine sector based on company name or other data
        sector = self._determine_sector(issuer_name)
        
        return {
            "accession_number": accession_number,
            "company_name": issuer_name,
            "company_cik": issuer_cik,
            "owner_name": owner_name,
            "owner_cik": owner_cik,
            "owner_title": owner_title,
            "transactions": transactions,
            "sector": sector,
            "filing_date": datetime.now().strftime("%Y-%m-%d"),  # This should be extracted from the filing
            "source_type": "xml",
        }
    
    def _parse_form4_text(self, text_data: str, accession_number: str) -> Dict:
        """
        Parse Form 4 text data as a fallback.
        
        Args:
            text_data: Text content of the Form 4 filing
            accession_number: The accession number of the filing
            
        Returns:
            Parsed Form 4 data
        """
        # This is a simplified parser for the text version
        # In a production environment, this would be more robust
        lines = text_data.split("\n")
        
        issuer_name = ""
        issuer_cik = ""
        owner_name = ""
        owner_title = ""
        transactions = []
        
        for i, line in enumerate(lines):
            if "ISSUER'S NAME" in line or "ISSUER NAME" in line:
                if i + 1 < len(lines):
                    issuer_name = lines[i + 1].strip()
            
            if "ISSUER'S CIK" in line or "ISSUER CIK" in line:
                if i + 1 < len(lines):
                    issuer_cik = lines[i + 1].strip()
            
            if "REPORTING OWNER'S NAME" in line or "REPORTING OWNER NAME" in line:
                if i + 1 < len(lines):
                    owner_name = lines[i + 1].strip()
            
            if "OFFICER TITLE" in line:
                if i + 1 < len(lines):
                    owner_title = lines[i + 1].strip()
            
            # Very simplified transaction parsing
            if "TRANSACTION CODE" in line and "SHARES" in line and "PRICE" in line:
                # This is a header line for transactions
                for j in range(i + 1, min(i + 10, len(lines))):
                    if lines[j].strip() and not lines[j].startswith("--"):
                        parts = lines[j].split()
                        if len(parts) >= 3:
                            try:
                                code = parts[0]
                                shares = float(parts[1].replace(",", ""))
                                price = float(parts[2].replace("$", "").replace(",", ""))
                                
                                transactions.append({
                                    "security_title": "Common Stock",  # Default
                                    "date": datetime.now().strftime("%Y-%m-%d"),  # Should extract from filing
                                    "code": code,
                                    "shares": shares,
                                    "price_per_share": price,
                                    "total_value": shares * price,
                                })
                            except (ValueError, IndexError):
                                continue
        
        # Determine sector based on company name
        sector = self._determine_sector(issuer_name)
        
        return {
            "accession_number": accession_number,
            "company_name": issuer_name,
            "company_cik": issuer_cik,
            "owner_name": owner_name,
            "owner_title": owner_title,
            "transactions": transactions,
            "sector": sector,
            "filing_date": datetime.now().strftime("%Y-%m-%d"),
            "source_type": "text",
        }
    
    def _determine_sector(self, company_name: str) -> str:
        """
        Determine the sector of a company based on its name or other data.
        
        Args:
            company_name: The name of the company
            
        Returns:
            The sector classification (Technology, Medicine, Real Estate, or Other)
        """
        # This is a simplified implementation
        # In a production environment, this would use a more robust classification system
        company_name_lower = company_name.lower()
        
        tech_keywords = [
            "tech", "software", "hardware", "semiconductor", "computer", "electronics",
            "digital", "cyber", "data", "cloud", "internet", "telecom", "ai", "artificial intelligence",
            "machine learning", "blockchain", "crypto", "network", "systems", "information",
        ]
        
        medicine_keywords = [
            "health", "pharma", "bio", "med", "drug", "therapeutic", "diagnostic",
            "hospital", "clinic", "patient", "doctor", "medical", "healthcare", "life sciences",
            "genetics", "genomics", "vaccine", "treatment", "therapy", "care",
        ]
        
        real_estate_keywords = [
            "real estate", "property", "reit", "housing", "apartment", "commercial",
            "residential", "lease", "rent", "mortgage", "land", "development", "construction",
            "building", "home", "realty", "properties",
        ]
        
        # Check for keyword matches
        for keyword in tech_keywords:
            if keyword in company_name_lower:
                return "Technology"
                
        for keyword in medicine_keywords:
            if keyword in company_name_lower:
                return "Medicine"
                
        for keyword in real_estate_keywords:
            if keyword in company_name_lower:
                return "Real Estate"
                
        return "Other"
    
    async def get_largest_trades_by_sector(
        self, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit_per_sector: int = 3,
    ) -> Dict[str, List[Dict]]:
        """
        Get the largest trades by sector.
        
        Args:
            start_date: Optional start date for filings
            end_date: Optional end date for filings
            limit_per_sector: Number of top trades to return per sector
            
        Returns:
            Dictionary mapping sectors to lists of largest trades
        """
        # Default to last 30 days if no dates provided
        if not start_date:
            start_date = datetime.now() - timedelta(days=30)
        if not end_date:
            end_date = datetime.now()
            
        # Get recent Form 4 filings
        filings = await self.get_form4_filings(start_date=start_date, end_date=end_date, limit=500)
        
        # Process each filing to get detailed transaction data
        all_trades = []
        for filing in filings:
            try:
                details = await self.get_form4_details(filing["accession_number"])
                for transaction in details["transactions"]:
                    all_trades.append({
                        **transaction,
                        "company_name": details["company_name"],
                        "company_cik": details["company_cik"],
                        "owner_name": details["owner_name"],
                        "owner_title": details["owner_title"],
                        "sector": details["sector"],
                        "filing_date": details["filing_date"],
                        "accession_number": details["accession_number"],
                    })
            except Exception as e:
                logger.error(f"Error processing filing {filing['accession_number']}: {str(e)}")
                continue
        
        # Group trades by sector
        trades_by_sector = {
            "Technology": [],
            "Medicine": [],
            "Real Estate": [],
            "Other": [],
        }
        
        for trade in all_trades:
            sector = trade["sector"]
            if sector in trades_by_sector:
                trades_by_sector[sector].append(trade)
            else:
                trades_by_sector["Other"].append(trade)
        
        # Sort each sector's trades by total value and take the top N
        result = {}
        for sector, trades in trades_by_sector.items():
            sorted_trades = sorted(trades, key=lambda x: x["total_value"], reverse=True)
            result[sector] = sorted_trades[:limit_per_sector]
        
        return result


# Create a singleton instance
sec_api_service = SECAPIService()
