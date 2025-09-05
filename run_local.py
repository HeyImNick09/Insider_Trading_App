"""
Standalone launcher for Insider Trading Application with SQLite support
This script provides a Docker-free way to run the application for testing
"""
import os
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Add the project directory to Python path
project_dir = Path(__file__).parent.absolute()
sys.path.append(str(project_dir))

# Set environment variables for SQLite configuration
os.environ["DATABASE_URL"] = "sqlite:///./insider_trading.db"
os.environ["USE_SQLITE"] = "true"
os.environ["TESTING"] = "true"
os.environ["DISABLE_REDIS"] = "true"
os.environ["DISABLE_SCHEDULED_TASKS"] = "true"

# Import after environment variables are set
from app.core.config_sqlite import settings
from app.db.sqlite_session_sync import create_db_and_tables, init_db
import uvicorn

def setup_database():
    """Create database tables"""
    logger.info("Creating database tables...")
    create_db_and_tables()
    init_db()
    logger.info("Database setup complete!")

def main():
    """Main entry point for the application"""
    logger.info("Starting Insider Trading Application in standalone mode")
    logger.info("Setting up SQLite database...")
    
    # Run database setup
    setup_database()
    
    # Start the FastAPI application
    logger.info("Starting FastAPI application...")
    uvicorn.run(
        "app.main_sqlite:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info",
    )

if __name__ == "__main__":
    main()
