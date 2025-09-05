"""
Minimal FastAPI application with SQLite for the Insider Trading App
"""
import os
import sqlite3
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel

# Import custom modules
from error_handling import setup_error_handling as setup_error_handlers, ErrorHandlingMiddleware as log_request_middleware
from monitoring import setup_monitoring, router as monitoring_router
from broker_api import broker_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Database path
DB_PATH = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")

# Security settings
SECRET_KEY = os.environ.get("SECRET_KEY", "insecure-secret-key-for-dev-only")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create FastAPI app
app = FastAPI(
    title="Insider Trading API",
    description="API for insider trading detection and broker integration",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware for logging and monitoring
app.middleware("http")(log_request_middleware)

# Setup error handlers and monitoring
setup_error_handlers(app)
setup_monitoring(app)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class UserBase(BaseModel):
    email: str
    full_name: str | None = None
    is_active: bool = True
    is_superuser: bool = False

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

# Database functions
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

# Security functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hashed password"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# User functions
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

# Authentication dependencies
def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current user from token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user_by_email(token_data.username)
    if user is None:
        raise credentials_exception
    return user

def get_current_active_user(current_user: dict = Depends(get_current_user)):
    """Get current active user"""
    if not current_user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Initialize database
@app.on_event("startup")
def startup_db_client():
    """Initialize database on startup"""
    try:
        init_db()
        logger.info("SQLite database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

# Include routers
app.include_router(monitoring_router)
app.include_router(broker_router)

# Routes
from fastapi.responses import HTMLResponse, RedirectResponse

@app.get("/", response_class=HTMLResponse)
def root():
    """Root endpoint with HTML response for better browser visualization"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Insider Trading Detection API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                line-height: 1.6;
                color: #333;
            }
            h1 {
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 10px;
            }
            .status {
                display: inline-block;
                background-color: #27ae60;
                color: white;
                padding: 5px 10px;
                border-radius: 4px;
                font-weight: bold;
            }
            .container {
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 20px;
                margin-top: 20px;
            }
            .button {
                display: inline-block;
                background-color: #3498db;
                color: white;
                padding: 10px 20px;
                text-decoration: none;
                border-radius: 4px;
                font-weight: bold;
                margin-top: 15px;
            }
            .button:hover {
                background-color: #2980b9;
            }
        </style>
    </head>
    <body>
        <h1>Insider Trading Detection API</h1>
        <p><span class="status">ONLINE</span> - Development Environment</p>
        
        <div class="container">
            <h2>Application Information</h2>
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Status:</strong> Running</p>
            <p><strong>Database:</strong> SQLite (Local)</p>
            <p><strong>Authentication:</strong> JWT Token-based</p>
            
            <h2>Available Actions</h2>
            <p>This API provides endpoints for insider trading detection, risk management, and broker integration.</p>
            <p>You can now connect to trading platforms and execute trades based on insider filing signals.</p>
            <a href="/docs" class="button">API Documentation</a>
            <a href="/api/monitoring/health" class="button" style="background-color: #27ae60;">System Health</a>
        </div>
    </body>
    </html>
    """

@app.get("/api")
def api_info():
    """API info endpoint (JSON response)"""
    return {
        "status": "online",
        "message": "Insider Trading Detection API - Development environment",
        "version": "1.0.0",
        "documentation": "/docs",
        "broker_integration": "/api/broker",
        "monitoring": "/api/monitoring"
    }
    
@app.get("/redirect-to-docs")
def redirect_to_docs():
    """Redirect to API documentation"""
    return RedirectResponse(url="/docs")

@app.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login endpoint to get access token"""
    user = get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
def read_users_me(current_user: dict = Depends(get_current_active_user)):
    """Get current user info"""
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "full_name": current_user["full_name"],
        "is_active": current_user["is_active"],
        "is_superuser": current_user["is_superuser"]
    }

@app.get("/insider-filings")
def read_insider_filings(
    current_user: dict = Depends(get_current_active_user),
    limit: int = 100,
    offset: int = 0,
    ticker: str | None = None,
    cik: str | None = None,
    insider_name: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None
):
    """Get insider filings with optional filters"""
    filings = get_insider_filings(
        limit=limit,
        offset=offset,
        ticker=ticker,
        cik=cik,
        insider_name=insider_name,
        from_date=from_date,
        to_date=to_date
    )
    return {"results": filings, "count": len(filings)}

@app.get("/risk-profile")
def read_risk_profile(current_user: dict = Depends(get_current_active_user)):
    """Get user's risk profile"""
    profile = get_risk_profile(current_user["id"])
    if not profile:
        raise HTTPException(status_code=404, detail="Risk profile not found")
    return profile

if __name__ == "__main__":
    # Run the application
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("minimal_app:app", host="0.0.0.0", port=port, reload=True)
