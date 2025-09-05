"""
Simplified FastAPI application using direct SQLite connections
"""
import os
import logging
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt, JWTError
from pydantic import BaseModel
from datetime import datetime, timedelta
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Import our direct SQLite module
from app.db.sqlite_direct import (
    init_db, 
    get_user_by_email, 
    get_user_by_id,
    get_insider_filings,
    get_risk_profile
)
from app.core.security_simple import verify_password, get_password_hash, create_access_token, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

# Create FastAPI app
app = FastAPI(
    title="Insider Trading API (SQLite)",
    description="Simplified API for insider trading detection",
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

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# JWT settings are now imported from security_simple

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

# Authentication functions
# Using imported create_access_token from security_simple

def get_current_user(token: str = Depends(oauth2_scheme)):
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
    if not current_user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Initialize database
@app.on_event("startup")
def startup_db_client():
    try:
        init_db()
        logger.info("SQLite database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

# Routes
@app.get("/")
def root():
    return {
        "status": "online",
        "message": "Insider Trading Detection API (SQLite) - Development environment",
        "version": "1.0.0",
        "documentation": "/docs",
    }

@app.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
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
    profile = get_risk_profile(current_user["id"])
    if not profile:
        raise HTTPException(status_code=404, detail="Risk profile not found")
    return profile

if __name__ == "__main__":
    # Run the application
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("run_sqlite_direct:app", host="0.0.0.0", port=port, reload=True)
