"""
Insider Trading Application - Main Application

This is the main entry point for the Insider Trading Application.
It integrates all components including:
- Broker integrations (Alpaca, Interactive Brokers, TD Ameritrade)
- YFinance market data integration
- Broker failover mechanism
- API endpoints
- Trading signal generation
"""
# Import SQLAlchemy patch before any other imports
import sqlalchemy_patch

import os
import logging
import uuid
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.responses import HTMLResponse
from contextlib import asynccontextmanager

# Import error handlers
from exception_handlers import validation_exception_handler

# Import the unified API router
from api_router import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("insider_trading_app.log")
    ]
)
logger = logging.getLogger("insider_trading_app")

# Global broker manager instance
broker_manager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events for the FastAPI application
    """
    # Startup: Initialize components
    logger.info("Application starting up")
    
    yield
    
    # Shutdown: Clean up resources
    logger.info("Application shutting down")

# Create FastAPI app
app = FastAPI(
    title="Insider Trading Application",
    description="API for insider trading detection and trading automation",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
allowed_origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:8080",
    "http://127.0.0.1",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:8080"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID"]
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Add exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Include the unified API router
app.include_router(api_router, prefix="/api")

# Root endpoint
@app.get("/", 
    summary="API Root",
    description="Returns basic information about the Insider Trading Application API",
    tags=["System"],
    response_description="Basic application information and available endpoints")
async def root():
    """
    Root endpoint - returns basic information about the API
    """
    return {
        "name": "Insider Trading Application API",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
