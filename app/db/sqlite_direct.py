"""
Direct SQLite database handler without SQLAlchemy
"""
import os
import sqlite3
import logging
from typing import Dict, List, Any, Optional, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database path
DB_PATH = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables"""
    logger.info(f"Initializing SQLite database at {DB_PATH}")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        hashed_password TEXT NOT NULL,
        full_name TEXT,
        is_active BOOLEAN NOT NULL DEFAULT 1,
        is_superuser BOOLEAN NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create insider_filings table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS insider_filings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cik TEXT NOT NULL,
        company_name TEXT NOT NULL,
        ticker TEXT,
        insider_name TEXT NOT NULL,
        relationship TEXT,
        transaction_date TEXT NOT NULL,
        filing_date TEXT NOT NULL,
        transaction_type TEXT NOT NULL,
        shares REAL,
        price_per_share REAL,
        total_value REAL,
        shares_owned_after REAL,
        direct_or_indirect TEXT,
        form_type TEXT NOT NULL,
        sec_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create companies table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cik TEXT UNIQUE NOT NULL,
        ticker TEXT UNIQUE,
        name TEXT NOT NULL,
        sector TEXT,
        industry TEXT,
        market_cap REAL,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create alerts table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        alert_type TEXT NOT NULL,
        ticker TEXT,
        cik TEXT,
        threshold REAL,
        is_active BOOLEAN NOT NULL DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create notifications table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        alert_id INTEGER,
        message TEXT NOT NULL,
        is_read BOOLEAN NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (alert_id) REFERENCES alerts (id)
    )
    ''')
    
    # Create risk_profiles table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS risk_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        max_position_size REAL NOT NULL DEFAULT 0.05,
        stop_loss_percent REAL NOT NULL DEFAULT 0.05,
        take_profit_percent REAL NOT NULL DEFAULT 0.15,
        max_sector_exposure REAL NOT NULL DEFAULT 0.25,
        circuit_breaker_threshold REAL NOT NULL DEFAULT 0.10,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create admin user if it doesn't exist
    from app.core.security_simple import get_password_hash
    
    cursor.execute("SELECT * FROM users WHERE email = ?", ("admin@example.com",))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (email, hashed_password, full_name, is_active, is_superuser) VALUES (?, ?, ?, ?, ?)",
            (
                "admin@example.com",
                get_password_hash("admin"),
                "Administrator",
                True,
                True
            )
        )
        logger.info("Created admin user")
    
    conn.commit()
    conn.close()
    logger.info("Database initialization complete")

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get user by email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return dict(user)
    return None

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return dict(user)
    return None

def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (email, hashed_password, full_name, is_active, is_superuser) VALUES (?, ?, ?, ?, ?)",
        (
            user_data["email"],
            user_data["hashed_password"],
            user_data.get("full_name", ""),
            user_data.get("is_active", True),
            user_data.get("is_superuser", False)
        )
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return get_user_by_id(user_id)

def update_user(user_id: int, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Update user data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build update query dynamically based on provided fields
    fields = []
    values = []
    for key, value in user_data.items():
        if key in ["email", "hashed_password", "full_name", "is_active", "is_superuser"]:
            fields.append(f"{key} = ?")
            values.append(value)
    
    if not fields:
        conn.close()
        return None
    
    query = f"UPDATE users SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
    values.append(user_id)
    
    cursor.execute(query, values)
    conn.commit()
    conn.close()
    
    return get_user_by_id(user_id)

def get_insider_filings(
    limit: int = 100, 
    offset: int = 0,
    ticker: Optional[str] = None,
    cik: Optional[str] = None,
    insider_name: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get insider filings with optional filters"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM insider_filings WHERE 1=1"
    params = []
    
    if ticker:
        query += " AND ticker = ?"
        params.append(ticker)
    
    if cik:
        query += " AND cik = ?"
        params.append(cik)
    
    if insider_name:
        query += " AND insider_name LIKE ?"
        params.append(f"%{insider_name}%")
    
    if from_date:
        query += " AND transaction_date >= ?"
        params.append(from_date)
    
    if to_date:
        query += " AND transaction_date <= ?"
        params.append(to_date)
    
    query += " ORDER BY transaction_date DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    filings = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return filings

def create_insider_filing(filing_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new insider filing record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    fields = [
        "cik", "company_name", "ticker", "insider_name", "relationship",
        "transaction_date", "filing_date", "transaction_type", "shares",
        "price_per_share", "total_value", "shares_owned_after", 
        "direct_or_indirect", "form_type", "sec_url"
    ]
    
    placeholders = ", ".join(["?"] * len(fields))
    values = [filing_data.get(field) for field in fields]
    
    cursor.execute(
        f"INSERT INTO insider_filings ({', '.join(fields)}) VALUES ({placeholders})",
        values
    )
    
    filing_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Return the created filing
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM insider_filings WHERE id = ?", (filing_id,))
    filing = dict(cursor.fetchone())
    conn.close()
    
    return filing

def get_risk_profile(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user's risk profile"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM risk_profiles WHERE user_id = ?", (user_id,))
    profile = cursor.fetchone()
    conn.close()
    
    if profile:
        return dict(profile)
    
    # Create default profile if none exists
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO risk_profiles (user_id) VALUES (?)",
        (user_id,)
    )
    profile_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM risk_profiles WHERE id = ?", (profile_id,))
    profile = cursor.fetchone()
    conn.close()
    
    return dict(profile) if profile else None
