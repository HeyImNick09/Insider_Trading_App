"""
Sample data insertion script for the Insider Trading Application.
This script populates the database with realistic test data for development and testing.
"""
import os
import sqlite3
import random
from datetime import datetime, timedelta
import logging
from passlib.context import CryptContext

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Database path
DB_PATH = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")

# Password context for hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Sample data
COMPANIES = [
    {"name": "Apple Inc.", "ticker": "AAPL", "cik": "0000320193", "sector": "Technology"},
    {"name": "Microsoft Corporation", "ticker": "MSFT", "cik": "0000789019", "sector": "Technology"},
    {"name": "Amazon.com Inc.", "ticker": "AMZN", "cik": "0001018724", "sector": "Consumer Cyclical"},
    {"name": "Tesla Inc.", "ticker": "TSLA", "cik": "0001318605", "sector": "Automotive"},
    {"name": "Alphabet Inc.", "ticker": "GOOGL", "cik": "0001652044", "sector": "Technology"},
    {"name": "Meta Platforms Inc.", "ticker": "META", "cik": "0001326801", "sector": "Technology"},
    {"name": "NVIDIA Corporation", "ticker": "NVDA", "cik": "0001045810", "sector": "Technology"},
    {"name": "Johnson & Johnson", "ticker": "JNJ", "cik": "0000200406", "sector": "Healthcare"},
    {"name": "Pfizer Inc.", "ticker": "PFE", "cik": "0000078003", "sector": "Healthcare"},
    {"name": "JPMorgan Chase & Co.", "ticker": "JPM", "cik": "0000019617", "sector": "Financial Services"},
    {"name": "Bank of America Corp", "ticker": "BAC", "cik": "0000070858", "sector": "Financial Services"},
    {"name": "Walmart Inc.", "ticker": "WMT", "cik": "0000104169", "sector": "Consumer Defensive"},
    {"name": "Exxon Mobil Corporation", "ticker": "XOM", "cik": "0000034088", "sector": "Energy"},
    {"name": "Chevron Corporation", "ticker": "CVX", "cik": "0000093410", "sector": "Energy"},
    {"name": "Coca-Cola Company", "ticker": "KO", "cik": "0000021344", "sector": "Consumer Defensive"}
]

INSIDERS = [
    {"name": "John Smith", "relationship": "CEO"},
    {"name": "Jane Doe", "relationship": "CFO"},
    {"name": "Robert Johnson", "relationship": "Director"},
    {"name": "Emily Williams", "relationship": "COO"},
    {"name": "Michael Brown", "relationship": "CTO"},
    {"name": "Sarah Davis", "relationship": "Director"},
    {"name": "David Miller", "relationship": "10% Owner"},
    {"name": "Jennifer Wilson", "relationship": "SVP"},
    {"name": "Thomas Moore", "relationship": "EVP"},
    {"name": "Lisa Taylor", "relationship": "Director"}
]

TRANSACTION_TYPES = [
    "P - Purchase", 
    "S - Sale", 
    "A - Grant", 
    "D - Sale to Loss", 
    "G - Gift", 
    "M - Exercise of Options"
]

USERS = [
    {"email": "user1@example.com", "password": "password1", "full_name": "User One", "is_superuser": False},
    {"email": "user2@example.com", "password": "password2", "full_name": "User Two", "is_superuser": False},
    {"email": "analyst@example.com", "password": "analyst123", "full_name": "Senior Analyst", "is_superuser": False},
    {"email": "manager@example.com", "password": "manager123", "full_name": "Risk Manager", "is_superuser": True}
]

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_password_hash(password: str) -> str:
    """Hash password"""
    return pwd_context.hash(password)

def random_date(start_date, end_date):
    """Generate a random date between start_date and end_date"""
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    return start_date + timedelta(days=random_number_of_days)

def insert_users():
    """Insert sample users"""
    logger.info("Inserting sample users...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for user in USERS:
        # Check if user already exists
        cursor.execute("SELECT * FROM users WHERE email = ?", (user["email"],))
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO users (email, hashed_password, full_name, is_active, is_superuser) VALUES (?, ?, ?, ?, ?)",
                (
                    user["email"],
                    get_password_hash(user["password"]),
                    user["full_name"],
                    True,
                    user["is_superuser"]
                )
            )
            logger.info(f"Created user: {user['email']}")
    
    conn.commit()
    conn.close()

def insert_risk_profiles():
    """Insert risk profiles for users"""
    logger.info("Inserting risk profiles...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all users
    cursor.execute("SELECT id FROM users")
    users = cursor.fetchall()
    
    for user in users:
        user_id = user["id"]
        
        # Check if profile already exists
        cursor.execute("SELECT * FROM risk_profiles WHERE user_id = ?", (user_id,))
        if cursor.fetchone() is None:
            # Create random risk profile
            max_position_size = round(random.uniform(0.02, 0.10), 2)
            stop_loss_percent = round(random.uniform(0.03, 0.07), 2)
            take_profit_percent = round(random.uniform(0.10, 0.25), 2)
            max_sector_exposure = round(random.uniform(0.15, 0.30), 2)
            circuit_breaker_threshold = round(random.uniform(0.08, 0.15), 2)
            
            cursor.execute(
                """
                INSERT INTO risk_profiles 
                (user_id, max_position_size, stop_loss_percent, take_profit_percent, 
                max_sector_exposure, circuit_breaker_threshold)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    max_position_size,
                    stop_loss_percent,
                    take_profit_percent,
                    max_sector_exposure,
                    circuit_breaker_threshold
                )
            )
            logger.info(f"Created risk profile for user ID: {user_id}")
    
    conn.commit()
    conn.close()

def insert_insider_filings():
    """Insert sample insider filings"""
    logger.info("Inserting sample insider filings...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if we already have filings
    cursor.execute("SELECT COUNT(*) as count FROM insider_filings")
    count = cursor.fetchone()["count"]
    
    if count > 0:
        logger.info(f"Database already has {count} insider filings. Skipping insertion.")
        conn.close()
        return
    
    # Generate random filings
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)  # Last year
    
    filings_to_insert = []
    for _ in range(500):  # Generate 500 random filings
        company = random.choice(COMPANIES)
        insider = random.choice(INSIDERS)
        transaction_type = random.choice(TRANSACTION_TYPES)
        
        # Generate random transaction data
        shares = round(random.uniform(100, 10000), 0)
        price = round(random.uniform(10, 500), 2)
        total_value = shares * price
        shares_after = shares if "P" in transaction_type else max(0, random.uniform(0, 50000))
        
        # Generate random dates
        transaction_date = random_date(start_date, end_date)
        filing_date = transaction_date + timedelta(days=random.randint(1, 5))
        
        # Format dates as strings
        transaction_date_str = transaction_date.strftime("%Y-%m-%d")
        filing_date_str = filing_date.strftime("%Y-%m-%d")
        
        filings_to_insert.append((
            company["cik"],
            company["name"],
            company["ticker"],
            insider["name"],
            insider["relationship"],
            transaction_date_str,
            filing_date_str,
            transaction_type,
            shares,
            price,
            total_value,
            shares_after,
            random.choice(["D", "I"]),  # Direct or Indirect
            "Form 4",
            f"https://www.sec.gov/Archives/edgar/data/{company['cik']}/000000000000000/form4.xml"
        ))
    
    # Insert in batches
    batch_size = 100
    for i in range(0, len(filings_to_insert), batch_size):
        batch = filings_to_insert[i:i+batch_size]
        cursor.executemany(
            """
            INSERT INTO insider_filings 
            (cik, company_name, ticker, insider_name, relationship, transaction_date, 
            filing_date, transaction_type, shares, price_per_share, total_value, 
            shares_owned_after, direct_or_indirect, form_type, sec_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            batch
        )
        conn.commit()
        logger.info(f"Inserted batch of {len(batch)} filings")
    
    conn.close()
    logger.info(f"Successfully inserted {len(filings_to_insert)} insider filings")

def main():
    """Main function to insert all sample data"""
    logger.info(f"Starting sample data insertion for database at {DB_PATH}")
    
    try:
        # Check if database exists
        if not os.path.exists(DB_PATH):
            logger.error(f"Database file not found at {DB_PATH}")
            logger.info("Please run the application first to initialize the database")
            return
        
        # Insert data
        insert_users()
        insert_risk_profiles()
        insert_insider_filings()
        
        logger.info("Sample data insertion completed successfully")
    except Exception as e:
        logger.error(f"Error inserting sample data: {e}")
        raise

if __name__ == "__main__":
    main()
