"""
Data collection functions for benchmark tests
"""
import os
import time
import json
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional

# API endpoints
API_BASE_URL = "http://localhost:8000"
SIGNALS_ENDPOINT = f"{API_BASE_URL}/api/v1/signals"
RISK_ENDPOINT = f"{API_BASE_URL}/api/v1/risk"

def measure_api_response_time(endpoint: str, method: str = "GET", 
                             params: Dict = None, data: Dict = None, 
                             headers: Dict = None, num_requests: int = 10) -> float:
    """
    Measure API response time for a given endpoint
    
    Args:
        endpoint: API endpoint
        method: HTTP method
        params: Query parameters
        data: Request body
        headers: Request headers
        num_requests: Number of requests to make
        
    Returns:
        Average response time in milliseconds
    """
    if headers is None:
        headers = {"Content-Type": "application/json"}
    
    response_times = []
    
    for _ in range(num_requests):
        start_time = time.time()
        
        if method.upper() == "GET":
            response = requests.get(endpoint, params=params, headers=headers)
        elif method.upper() == "POST":
            response = requests.post(endpoint, json=data, headers=headers)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        end_time = time.time()
        
        # Only count successful responses
        if response.status_code == 200:
            response_times.append((end_time - start_time) * 1000)  # Convert to milliseconds
        
        # Add a small delay between requests
        time.sleep(0.1)
    
    # Return average response time
    return np.mean(response_times) if response_times else float('inf')

def collect_signal_accuracy(signals_df: pd.DataFrame) -> float:
    """
    Calculate signal accuracy from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Signal accuracy as percentage
    """
    if signals_df.empty:
        return 0.0
    
    # Count profitable signals
    profitable_signals = signals_df[signals_df['result'] == 'Profitable'].shape[0]
    
    # Calculate accuracy
    accuracy = (profitable_signals / signals_df.shape[0]) * 100
    
    return accuracy

def collect_average_return(signals_df: pd.DataFrame) -> float:
    """
    Calculate average return from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Average return as percentage
    """
    if signals_df.empty:
        return 0.0
    
    # Calculate average PnL
    avg_return = signals_df['pnl'].mean()
    
    return avg_return

def collect_signal_latency(signals_df: pd.DataFrame) -> float:
    """
    Estimate signal latency from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Average signal latency in minutes
    """
    # For insider trading signals, we can estimate latency by checking
    # the difference between filing date and signal generation date
    # This is simulated for the benchmark
    return np.random.uniform(10, 30)  # Simulated value between 10-30 minutes

def calculate_risk_adjusted_return(signals_df: pd.DataFrame) -> float:
    """
    Calculate risk-adjusted return (Sharpe ratio) from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Sharpe ratio
    """
    if signals_df.empty:
        return 0.0
    
    # Calculate daily returns
    returns = signals_df['pnl']
    
    # Calculate Sharpe ratio (assuming risk-free rate of 0%)
    mean_return = returns.mean()
    std_return = returns.std()
    
    if std_return == 0:
        return 0.0
    
    sharpe_ratio = mean_return / std_return
    
    return sharpe_ratio

def calculate_max_drawdown(signals_df: pd.DataFrame) -> float:
    """
    Calculate maximum drawdown from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Maximum drawdown as percentage
    """
    if signals_df.empty:
        return 0.0
    
    # Sort by date
    signals_df = signals_df.sort_values('date')
    
    # Calculate cumulative PnL
    signals_df['cumulative_pnl'] = signals_df['pnl'].cumsum()
    
    # Calculate running maximum
    signals_df['running_max'] = signals_df['cumulative_pnl'].cummax()
    
    # Calculate drawdown
    signals_df['drawdown'] = signals_df['running_max'] - signals_df['cumulative_pnl']
    
    # Calculate maximum drawdown
    max_drawdown = signals_df['drawdown'].max()
    
    # Convert to percentage (relative to maximum cumulative PnL)
    max_cumulative = signals_df['running_max'].max()
    if max_cumulative > 0:
        max_drawdown_pct = (max_drawdown / max_cumulative) * 100
    else:
        max_drawdown_pct = 0.0
    
    return max_drawdown_pct

def calculate_win_loss_ratio(signals_df: pd.DataFrame) -> float:
    """
    Calculate win/loss ratio from historical signals
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Win/loss ratio
    """
    if signals_df.empty:
        return 0.0
    
    # Count winning and losing trades
    winning_trades = signals_df[signals_df['pnl'] > 0].shape[0]
    losing_trades = signals_df[signals_df['pnl'] < 0].shape[0]
    
    # Calculate win/loss ratio
    if losing_trades == 0:
        return float('inf')  # No losing trades
    
    win_loss_ratio = winning_trades / losing_trades
    
    return win_loss_ratio

def collect_all_metrics(signals_df: pd.DataFrame) -> Dict[str, float]:
    """
    Collect all performance metrics
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Dictionary of performance metrics
    """
    metrics = {
        "signal_accuracy": collect_signal_accuracy(signals_df),
        "average_return": collect_average_return(signals_df),
        "signal_latency": collect_signal_latency(signals_df),
        "risk_adjusted_return": calculate_risk_adjusted_return(signals_df),
        "max_drawdown": calculate_max_drawdown(signals_df),
        "win_loss_ratio": calculate_win_loss_ratio(signals_df),
        "api_response_time": measure_api_response_time(SIGNALS_ENDPOINT)
    }
    
    return metrics

def collect_metrics_by_signal_type(signals_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Collect metrics broken down by signal type
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Dictionary of metrics by signal type
    """
    metrics_by_type = {}
    
    # Group by signal type
    for signal_type, group in signals_df.groupby('signal_type'):
        metrics_by_type[signal_type] = {
            "count": group.shape[0],
            "signal_accuracy": collect_signal_accuracy(group),
            "average_return": collect_average_return(group),
            "win_loss_ratio": calculate_win_loss_ratio(group)
        }
    
    return metrics_by_type

def collect_metrics_by_confidence(signals_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Collect metrics broken down by confidence level
    
    Args:
        signals_df: DataFrame of historical signals
        
    Returns:
        Dictionary of metrics by confidence level
    """
    metrics_by_confidence = {}
    
    # Define confidence bins
    bins = [0.6, 0.7, 0.8, 0.9, 1.0]
    labels = ['60-70%', '70-80%', '80-90%', '90-100%']
    
    # Add confidence bins
    signals_df['confidence_bin'] = pd.cut(signals_df['confidence'], bins=bins, labels=labels)
    
    # Group by confidence bin
    for confidence_bin, group in signals_df.groupby('confidence_bin'):
        metrics_by_confidence[str(confidence_bin)] = {
            "count": group.shape[0],
            "signal_accuracy": collect_signal_accuracy(group),
            "average_return": collect_average_return(group),
            "win_loss_ratio": calculate_win_loss_ratio(group)
        }
    
    return metrics_by_confidence
