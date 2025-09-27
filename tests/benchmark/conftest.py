"""
Pytest configuration for benchmark tests
"""
import os
import sys
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

# Competitor platforms for benchmarking
COMPETITORS = {
    "TradingView": {
        "description": "Popular trading platform with technical analysis tools",
        "signal_types": ["Technical Patterns", "Indicators", "Screeners"],
        "api_available": True,
        "insider_trading": False,
        "risk_management": True,
    },
    "Bloomberg Terminal": {
        "description": "Professional market data, news, and analytics platform",
        "signal_types": ["News", "Analyst Ratings", "Insider Trading", "Economic Indicators"],
        "api_available": True,
        "insider_trading": True,
        "risk_management": True,
    },
    "Alpaca Algo": {
        "description": "Algorithmic trading platform with market data",
        "signal_types": ["Technical Indicators", "Market Data"],
        "api_available": True,
        "insider_trading": False,
        "risk_management": True,
    },
    "FinViz": {
        "description": "Stock screener and visualization platform",
        "signal_types": ["Technical Patterns", "Insider Trading", "News"],
        "api_available": False,
        "insider_trading": True,
        "risk_management": False,
    },
    "TipRanks": {
        "description": "Financial analyst tracking and stock research platform",
        "signal_types": ["Analyst Ratings", "Insider Trading", "News"],
        "api_available": True,
        "insider_trading": True,
        "risk_management": False,
    }
}

# Performance metrics for benchmarking
PERFORMANCE_METRICS = {
    "signal_accuracy": {
        "description": "Percentage of signals that resulted in profitable trades",
        "unit": "%",
        "higher_is_better": True,
    },
    "average_return": {
        "description": "Average percentage return per signal",
        "unit": "%",
        "higher_is_better": True,
    },
    "signal_latency": {
        "description": "Time between event occurrence and signal generation",
        "unit": "minutes",
        "higher_is_better": False,
    },
    "risk_adjusted_return": {
        "description": "Return adjusted for risk (Sharpe ratio)",
        "unit": "ratio",
        "higher_is_better": True,
    },
    "max_drawdown": {
        "description": "Maximum observed loss from peak to trough",
        "unit": "%",
        "higher_is_better": False,
    },
    "win_loss_ratio": {
        "description": "Ratio of winning trades to losing trades",
        "unit": "ratio",
        "higher_is_better": True,
    },
    "api_response_time": {
        "description": "Average API response time",
        "unit": "ms",
        "higher_is_better": False,
    },
}

# Benchmark data (simulated for competitors)
@pytest.fixture
def benchmark_data():
    """
    Generate benchmark data for our application and competitors
    """
    np.random.seed(42)  # For reproducibility
    
    # Our application's actual metrics (to be measured in tests)
    our_app = {
        "name": "Insider Trading App",
        "signal_accuracy": None,  # Will be filled by tests
        "average_return": None,
        "signal_latency": None,
        "risk_adjusted_return": None,
        "max_drawdown": None,
        "win_loss_ratio": None,
        "api_response_time": None,
    }
    
    # Generate simulated data for competitors
    competitors_data = {}
    for name in COMPETITORS.keys():
        # Generate realistic but varied metrics
        competitors_data[name] = {
            "name": name,
            "signal_accuracy": np.random.uniform(55, 85),
            "average_return": np.random.uniform(1.0, 4.5),
            "signal_latency": np.random.uniform(5, 120),
            "risk_adjusted_return": np.random.uniform(0.8, 2.2),
            "max_drawdown": np.random.uniform(5, 25),
            "win_loss_ratio": np.random.uniform(0.8, 2.5),
            "api_response_time": np.random.uniform(50, 500),
        }
    
    return {
        "our_app": our_app,
        "competitors": competitors_data,
        "metrics": PERFORMANCE_METRICS,
    }

@pytest.fixture
def historical_signals():
    """
    Generate historical signal data for testing
    """
    # Create a date range for the past 90 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # List of symbols
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'PG']
    
    # Signal types
    signal_types = ['Insider Buy', 'Insider Sell', 'Earnings Beat', 'Earnings Miss', 
                   'Analyst Upgrade', 'Analyst Downgrade', 'Technical Pattern']
    
    # Generate random signals
    np.random.seed(42)
    num_signals = 200
    
    signals = []
    for _ in range(num_signals):
        date = np.random.choice(dates)
        symbol = np.random.choice(symbols)
        signal_type = np.random.choice(signal_types)
        
        # Determine direction based on signal type
        if signal_type in ['Insider Buy', 'Earnings Beat', 'Analyst Upgrade']:
            direction = 'BUY'
        else:
            direction = 'SELL'
        
        # Generate confidence score
        confidence = np.random.uniform(0.6, 0.95)
        
        # Generate result (more likely to be profitable if confidence is high)
        if np.random.random() < confidence:
            result = 'Profitable'
            pnl = np.random.uniform(0.5, 5.0)
        else:
            result = 'Loss'
            pnl = -np.random.uniform(0.5, 3.0)
        
        signals.append({
            'date': date.strftime('%Y-%m-%d'),
            'symbol': symbol,
            'signal_type': signal_type,
            'direction': direction,
            'confidence': round(confidence, 2),
            'result': result,
            'pnl': round(pnl, 2)
        })
    
    return pd.DataFrame(signals)
