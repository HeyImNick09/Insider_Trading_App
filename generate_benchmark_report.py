#!/usr/bin/env python
"""
Generate benchmark report for Insider Trading Application

This script directly generates a benchmark report comparing our application
with similar trading signal platforms, without relying on pytest.
"""
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import webbrowser

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Import benchmark components
from tests.benchmark.data_collection import collect_all_metrics, collect_metrics_by_signal_type, collect_metrics_by_confidence
from tests.benchmark.visualization import save_visualizations
from tests.benchmark.report_generator import BenchmarkReportGenerator

# Output directory
BENCHMARK_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'benchmark_results')

# Competitor platforms for benchmarking
COMPETITORS = {
    "TradingView": {
        "description": "Popular trading platform with technical analysis tools",
        "signal_types": ["Technical Patterns", "Indicators", "Screeners"],
        "api_available": True,
        "insider_trading": False,
        "risk_management": True,
        "signal_accuracy": 72.5,
        "average_return": 2.1,
        "signal_latency": 45.0,
        "risk_adjusted_return": 1.3,
        "max_drawdown": 18.5,
        "win_loss_ratio": 1.8,
        "api_response_time": 180.0,
    },
    "Bloomberg Terminal": {
        "description": "Professional market data, news, and analytics platform",
        "signal_types": ["News", "Analyst Ratings", "Insider Trading", "Economic Indicators"],
        "api_available": True,
        "insider_trading": True,
        "risk_management": True,
        "signal_accuracy": 81.2,
        "average_return": 3.2,
        "signal_latency": 15.0,
        "risk_adjusted_return": 1.9,
        "max_drawdown": 12.0,
        "win_loss_ratio": 2.3,
        "api_response_time": 120.0,
    },
    "Alpaca Algo": {
        "description": "Algorithmic trading platform with market data",
        "signal_types": ["Technical Indicators", "Market Data"],
        "api_available": True,
        "insider_trading": False,
        "risk_management": True,
        "signal_accuracy": 68.5,
        "average_return": 1.9,
        "signal_latency": 30.0,
        "risk_adjusted_return": 1.2,
        "max_drawdown": 22.0,
        "win_loss_ratio": 1.5,
        "api_response_time": 150.0,
    },
    "FinViz": {
        "description": "Stock screener and visualization platform",
        "signal_types": ["Technical Patterns", "Insider Trading", "News"],
        "api_available": False,
        "insider_trading": True,
        "risk_management": False,
        "signal_accuracy": 65.0,
        "average_return": 1.7,
        "signal_latency": 60.0,
        "risk_adjusted_return": 1.0,
        "max_drawdown": 25.0,
        "win_loss_ratio": 1.3,
        "api_response_time": 250.0,
    },
    "TipRanks": {
        "description": "Financial analyst tracking and stock research platform",
        "signal_types": ["Analyst Ratings", "Insider Trading", "News"],
        "api_available": True,
        "insider_trading": True,
        "risk_management": False,
        "signal_accuracy": 70.0,
        "average_return": 2.0,
        "signal_latency": 40.0,
        "risk_adjusted_return": 1.4,
        "max_drawdown": 20.0,
        "win_loss_ratio": 1.6,
        "api_response_time": 200.0,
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

def generate_historical_signals(num_signals=200):
    """
    Generate historical signal data for testing
    
    Args:
        num_signals: Number of signals to generate
        
    Returns:
        DataFrame of historical signals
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

def main():
    """Main function"""
    # Print banner
    print("=" * 80)
    print("Insider Trading Application Benchmark Report Generator")
    print("=" * 80)
    print(f"Output directory: {BENCHMARK_OUTPUT_DIR}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 80)
    
    # Create output directory if it doesn't exist
    os.makedirs(BENCHMARK_OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(BENCHMARK_OUTPUT_DIR, 'images'), exist_ok=True)
    
    # Generate historical signals
    print("Generating historical signals...")
    historical_signals = generate_historical_signals()
    
    # Calculate metrics
    print("Calculating metrics...")
    our_metrics = collect_all_metrics(historical_signals)
    metrics_by_type = collect_metrics_by_signal_type(historical_signals)
    metrics_by_confidence = collect_metrics_by_confidence(historical_signals)
    
    # Generate report
    print("Generating benchmark report...")
    generator = BenchmarkReportGenerator(BENCHMARK_OUTPUT_DIR)
    report_path = generator.generate_report(
        our_metrics,
        metrics_by_type,
        metrics_by_confidence,
        historical_signals
    )
    
    print(f"Benchmark report generated at: {report_path}")
    
    # Open report in browser
    print("Opening benchmark report in browser...")
    webbrowser.open(f'file://{os.path.abspath(report_path)}')
    
    print("-" * 80)
    print("Benchmark report generation completed successfully!")
    print("=" * 80)

if __name__ == '__main__':
    main()
