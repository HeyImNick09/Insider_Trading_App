"""
Configuration settings for Alpaca API integration.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Alpaca API credentials
ALPACA_API_KEY = os.environ.get('ALPACA_API_KEY', '')
ALPACA_API_SECRET = os.environ.get('ALPACA_API_SECRET', '')
ALPACA_PAPER_TRADING = os.environ.get('ALPACA_PAPER_TRADING', 'True').lower() == 'true'

# API key for testing
API_KEY = os.environ.get('TEST_API_KEY', 'test_api_key')

# API endpoints
ALPACA_PAPER_URL = 'https://paper-api.alpaca.markets'
ALPACA_LIVE_URL = 'https://api.alpaca.markets'
ALPACA_DATA_URL = 'https://data.alpaca.markets'

# Trading parameters
MAX_POSITION_SIZE = float(os.environ.get('MAX_POSITION_SIZE', '0.1'))  # 10% of portfolio by default
MAX_POSITIONS = int(os.environ.get('MAX_POSITIONS', '10'))
MIN_CONFIDENCE = float(os.environ.get('MIN_CONFIDENCE', '0.7'))  # Minimum confidence for signals

# Risk management parameters
STOP_LOSS_PERCENT = float(os.environ.get('STOP_LOSS_PERCENT', '0.05'))  # 5% stop loss by default
TAKE_PROFIT_PERCENT = float(os.environ.get('TAKE_PROFIT_PERCENT', '0.15'))  # 15% take profit by default
CIRCUIT_BREAKER_DAILY_LOSS = float(os.environ.get('CIRCUIT_BREAKER_DAILY_LOSS', '0.03'))  # 3% daily loss limit

# Signal evaluation parameters
PREFERRED_SIGNAL_TYPES = os.environ.get('PREFERRED_SIGNAL_TYPES', 'Insider Buy,Earnings Beat,Analyst Upgrade').split(',')
MIN_SIGNAL_AGE_MINUTES = int(os.environ.get('MIN_SIGNAL_AGE_MINUTES', '5'))
MAX_SIGNAL_AGE_HOURS = int(os.environ.get('MAX_SIGNAL_AGE_HOURS', '24'))

# Sector exposure limits
MAX_SECTOR_EXPOSURE = float(os.environ.get('MAX_SECTOR_EXPOSURE', '0.25'))  # 25% max exposure per sector
