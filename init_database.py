"""
Database initialization script for Insider Trading Application

This script creates the SQLite database and tables for insider trading data
and populates them with sample data.
"""
import os
import sqlite3
import logging
from datetime import datetime, timedelta
import random

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("init_database")

# Database schema
SCHEMA = """
-- Insider filings table
CREATE TABLE IF NOT EXISTS insider_filings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filing_date TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    ticker TEXT NOT NULL,
    company_name TEXT NOT NULL,
    insider_name TEXT NOT NULL,
    insider_title TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    shares INTEGER NOT NULL,
    price REAL NOT NULL,
    transaction_value REAL NOT NULL,
    filing_type TEXT NOT NULL,
    sec_url TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_insider_filings_ticker ON insider_filings(ticker);
CREATE INDEX IF NOT EXISTS idx_insider_filings_filing_date ON insider_filings(filing_date);
CREATE INDEX IF NOT EXISTS idx_insider_filings_transaction_type ON insider_filings(transaction_type);
"""

# Sample data
COMPANIES = [
    {"ticker": "AAPL", "name": "Apple Inc."},
    {"ticker": "MSFT", "name": "Microsoft Corporation"},
    {"ticker": "AMZN", "name": "Amazon.com, Inc."},
    {"ticker": "GOOGL", "name": "Alphabet Inc."},
    {"ticker": "META", "name": "Meta Platforms, Inc."},
    {"ticker": "TSLA", "name": "Tesla, Inc."},
    {"ticker": "NVDA", "name": "NVIDIA Corporation"},
    {"ticker": "JPM", "name": "JPMorgan Chase & Co."},
    {"ticker": "V", "name": "Visa Inc."},
    {"ticker": "PG", "name": "Procter & Gamble Company"}
]

INSIDERS = [
    {"name": "John Smith", "title": "CEO"},
    {"name": "Jane Doe", "title": "CFO"},
    {"name": "Robert Johnson", "title": "CTO"},
    {"name": "Emily Williams", "title": "COO"},
    {"name": "Michael Brown", "title": "Director"},
    {"name": "Sarah Davis", "title": "VP of Sales"},
    {"name": "David Miller", "title": "VP of Engineering"},
    {"name": "Jennifer Wilson", "title": "Board Member"},
    {"name": "James Taylor", "title": "President"},
    {"name": "Lisa Anderson", "title": "Chief Legal Officer"}
]

TRANSACTION_TYPES = ["P", "S"]  # P = Purchase, S = Sale
FILING_TYPES = ["Form 4", "Form 144", "Schedule 13D", "Schedule 13G"]

def create_database(db_path: str):
    """
    Create database and tables
    
    Args:
        db_path: Path to database file
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Execute schema
        cursor.executescript(SCHEMA)
        
        # Commit changes
        conn.commit()
        logger.info(f"Database created at {db_path}")
        
        return conn
    except Exception as e:
        logger.error(f"Error creating database: {str(e)}")
        raise

def generate_sample_data(conn: sqlite3.Connection, num_records: int = 100):
    """
    Generate sample insider filing data
    
    Args:
        conn: Database connection
        num_records: Number of records to generate
    """
    try:
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM insider_filings")
        count = cursor.fetchone()[0]
        
        if count > 0:
            logger.info(f"Database already contains {count} records, skipping sample data generation")
            return
        
        # Generate random data
        today = datetime.now()
        records = []
        
        for _ in range(num_records):
            # Random company
            company = random.choice(COMPANIES)
            ticker = company["ticker"]
            company_name = company["name"]
            
            # Random insider
            insider = random.choice(INSIDERS)
            insider_name = insider["name"]
            insider_title = insider["title"]
            
            # Random transaction
            transaction_type = random.choice(TRANSACTION_TYPES)
            shares = random.randint(1000, 50000)
            price = round(random.uniform(10, 500), 2)
            transaction_value = shares * price
            
            # Random dates
            days_ago = random.randint(1, 90)
            transaction_date = (today - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            filing_date = (today - timedelta(days=days_ago-random.randint(1, 3))).strftime("%Y-%m-%d")
            
            # Random filing type
            filing_type = random.choice(FILING_TYPES)
            
            # SEC URL
            sec_url = f"https://www.sec.gov/Archives/edgar/data/{random.randint(100000, 999999)}/{filing_type.lower().replace(' ', '')}.html"
            
            records.append((
                filing_date,
                transaction_date,
                ticker,
                company_name,
                insider_name,
                insider_title,
                transaction_type,
                shares,
                price,
                transaction_value,
                filing_type,
                sec_url
            ))
        
        # Insert records
        cursor.executemany(
            """
            INSERT INTO insider_filings (
                filing_date, transaction_date, ticker, company_name,
                insider_name, insider_title, transaction_type, shares,
                price, transaction_value, filing_type, sec_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records
        )
        
        # Commit changes
        conn.commit()
        logger.info(f"Generated {num_records} sample insider filing records")
    except Exception as e:
        logger.error(f"Error generating sample data: {str(e)}")
        raise

def init_database(db_path: str = "./data/insider_trading.db", num_records: int = 100):
    """
    Initialize database with schema and sample data
    
    Args:
        db_path: Path to database file
        num_records: Number of sample records to generate
    """
    try:
        # Create database and tables
        conn = create_database(db_path)
        
        # Generate sample data
        generate_sample_data(conn, num_records)
        
        # Close connection
        conn.close()
        
        logger.info("Database initialization complete")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise

if __name__ == "__main__":
    # Initialize database
    init_database()
