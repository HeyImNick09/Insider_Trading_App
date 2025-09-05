"""
Backend Server Runner Script

This script starts the FastAPI backend server for the Insider Trading Application.
It includes proper error handling, logging configuration, and environment variable setup.
"""
import os
import sys
import logging
import argparse
import uvicorn
import dotenv
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("backend_server.log")
    ]
)
logger = logging.getLogger("backend_runner")

def load_environment_variables():
    """Load environment variables from .env file if it exists"""
    env_path = Path('.env')
    if env_path.exists():
        logger.info(f"Loading environment variables from {env_path.absolute()}")
        dotenv.load_dotenv(env_path)
    else:
        logger.warning("No .env file found. Using default environment variables.")

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Run the Insider Trading Application backend server')
    parser.add_argument('--port', type=int, default=None, help='Port to run the server on')
    parser.add_argument('--host', type=str, default=None, help='Host to run the server on')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload on code changes')
    parser.add_argument('--log-level', type=str, default=None, choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'], 
                        help='Set the logging level')
    return parser.parse_args()

def main():
    """Run the FastAPI backend server"""
    try:
        # Load environment variables
        load_environment_variables()
        
        # Parse command line arguments
        args = parse_arguments()
        
        # Set log level if specified
        if args.log_level:
            logging.getLogger().setLevel(getattr(logging, args.log_level))
            logger.info(f"Log level set to {args.log_level}")
        
        # Get configuration from environment variables or command line arguments
        port = args.port if args.port is not None else int(os.environ.get("PORT", 8000))
        host = args.host if args.host is not None else os.environ.get("HOST", "0.0.0.0")
        reload = args.reload if args.reload else os.environ.get("RELOAD", "true").lower() == "true"
        
        # Set broker API environment variables if not already set
        if not os.environ.get("ALPACA_API_KEY") and not os.environ.get("ALPACA_API_SECRET"):
            logger.warning("No Alpaca API credentials found. Alpaca broker will not be available.")
        
        if not os.environ.get("IB_API_KEY") and not os.environ.get("IB_API_SECRET"):
            logger.warning("No Interactive Brokers API credentials found. IB broker will not be available.")
        
        if not os.environ.get("TD_CLIENT_ID") and not os.environ.get("TD_REFRESH_TOKEN"):
            logger.warning("No TD Ameritrade API credentials found. TD Ameritrade broker will not be available.")
        
        logger.info(f"Starting Insider Trading Application backend on {host}:{port}...")
        logger.info(f"Auto-reload is {'enabled' if reload else 'disabled'}")
        logger.info("Press Ctrl+C to stop the server")
        
        # Run the FastAPI application
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=reload,
            log_level=logging.getLogger().level
        )
    except Exception as e:
        logger.error(f"Failed to start backend server: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
