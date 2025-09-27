"""
Performance optimizations for high-frequency trading.
"""
import logging
import time
import threading
from functools import lru_cache
from typing import Dict, List, Any, Optional, Set, Callable
import concurrent.futures
from datetime import datetime, timedelta

import pandas as pd
import numpy as np

from ..connectors.alpaca_connector import AlpacaConnector

logger = logging.getLogger(__name__)

class PerformanceOptimizer:
    """
    Performance optimization utilities for high-frequency trading.
    Implements caching, parallel processing, and efficient data structures.
    """
    
    def __init__(self, alpaca_connector: AlpacaConnector):
        """
        Initialize performance optimizer
        
        Args:
            alpaca_connector: Alpaca API connector
        """
        self.alpaca = alpaca_connector
        
        # Cache for market data
        self.quote_cache = {}
        self.bar_cache = {}
        self.quote_cache_ttl = 1.0  # 1 second TTL for quotes
        self.bar_cache_ttl = 60.0   # 60 seconds TTL for bars
        
        # Thread pool for parallel processing
        self.thread_pool = concurrent.futures.ThreadPoolExecutor(max_workers=10)
        
        # Rate limiting
        self.rate_limits = {
            'get_account': {'calls': 0, 'last_reset': time.time(), 'limit': 60},  # 60 calls per minute
            'get_positions': {'calls': 0, 'last_reset': time.time(), 'limit': 60},
            'get_orders': {'calls': 0, 'last_reset': time.time(), 'limit': 60},
            'place_order': {'calls': 0, 'last_reset': time.time(), 'limit': 100},  # 100 calls per minute
            'get_bars': {'calls': 0, 'last_reset': time.time(), 'limit': 200}      # 200 calls per minute
        }
        
        logger.info("Performance optimizer initialized")
    
    def get_quote_cached(self, symbol: str) -> Dict[str, Any]:
        """
        Get quote with caching
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Quote data
        """
        current_time = time.time()
        
        # Check cache
        if symbol in self.quote_cache:
            cache_time, quote_data = self.quote_cache[symbol]
            
            # Return cached data if still valid
            if current_time - cache_time < self.quote_cache_ttl:
                return quote_data
        
        # Get fresh data
        quote_data = self.alpaca.get_latest_quote(symbol)
        
        # Update cache
        self.quote_cache[symbol] = (current_time, quote_data)
        
        return quote_data
    
    def get_bars_cached(self, symbol: str, timeframe: str = '1D', limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get bars with caching
        
        Args:
            symbol: Stock symbol
            timeframe: Bar timeframe
            limit: Maximum number of bars
            
        Returns:
            List of bars
        """
        cache_key = f"{symbol}_{timeframe}_{limit}"
        current_time = time.time()
        
        # Check cache
        if cache_key in self.bar_cache:
            cache_time, bar_data = self.bar_cache[cache_key]
            
            # Return cached data if still valid
            if current_time - cache_time < self.bar_cache_ttl:
                return bar_data
        
        # Get fresh data
        bar_data = self.alpaca.get_bars(symbol, timeframe, limit=limit)
        
        # Update cache
        self.bar_cache[cache_key] = (current_time, bar_data)
        
        return bar_data
    
    def get_quotes_parallel(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Get quotes for multiple symbols in parallel
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Dictionary of quotes by symbol
        """
        # Define worker function
        def get_quote_worker(symbol):
            try:
                return symbol, self.get_quote_cached(symbol)
            except Exception as e:
                logger.error(f"Error getting quote for {symbol}: {e}")
                return symbol, None
        
        # Submit tasks to thread pool
        futures = [self.thread_pool.submit(get_quote_worker, symbol) for symbol in symbols]
        
        # Collect results
        results = {}
        for future in concurrent.futures.as_completed(futures):
            symbol, quote = future.result()
            if quote:
                results[symbol] = quote
        
        return results
    
    def get_bars_parallel(self, symbols: List[str], timeframe: str = '1D', limit: int = 100) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get bars for multiple symbols in parallel
        
        Args:
            symbols: List of stock symbols
            timeframe: Bar timeframe
            limit: Maximum number of bars
            
        Returns:
            Dictionary of bars by symbol
        """
        # Define worker function
        def get_bars_worker(symbol):
            try:
                return symbol, self.get_bars_cached(symbol, timeframe, limit)
            except Exception as e:
                logger.error(f"Error getting bars for {symbol}: {e}")
                return symbol, None
        
        # Submit tasks to thread pool
        futures = [self.thread_pool.submit(get_bars_worker, symbol) for symbol in symbols]
        
        # Collect results
        results = {}
        for future in concurrent.futures.as_completed(futures):
            symbol, bars = future.result()
            if bars:
                results[symbol] = bars
        
        return results
    
    def place_orders_parallel(self, orders: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Place multiple orders in parallel
        
        Args:
            orders: List of order parameters
            
        Returns:
            Dictionary of order results by symbol
        """
        # Define worker function
        def place_order_worker(order_params):
            try:
                symbol = order_params['symbol']
                result = self.alpaca.place_order(**order_params)
                return symbol, result
            except Exception as e:
                logger.error(f"Error placing order for {order_params.get('symbol')}: {e}")
                return order_params.get('symbol'), None
        
        # Submit tasks to thread pool
        futures = [self.thread_pool.submit(place_order_worker, order) for order in orders]
        
        # Collect results
        results = {}
        for future in concurrent.futures.as_completed(futures):
            symbol, order_result = future.result()
            if order_result:
                results[symbol] = order_result
        
        return results
    
    def check_rate_limit(self, operation: str) -> bool:
        """
        Check if operation is within rate limits
        
        Args:
            operation: Operation name
            
        Returns:
            True if operation is allowed, False otherwise
        """
        if operation not in self.rate_limits:
            return True
        
        current_time = time.time()
        rate_info = self.rate_limits[operation]
        
        # Reset counter if minute has passed
        if current_time - rate_info['last_reset'] > 60:
            rate_info['calls'] = 0
            rate_info['last_reset'] = current_time
        
        # Check if limit reached
        if rate_info['calls'] >= rate_info['limit']:
            return False
        
        # Increment counter
        rate_info['calls'] += 1
        return True
    
    def optimize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Optimize DataFrame memory usage
        
        Args:
            df: DataFrame to optimize
            
        Returns:
            Optimized DataFrame
        """
        # Make a copy to avoid modifying the original
        result = df.copy()
        
        # Optimize numeric columns
        for col in result.select_dtypes(include=['int']).columns:
            # Downcast integers to smallest possible type
            result[col] = pd.to_numeric(result[col], downcast='integer')
        
        for col in result.select_dtypes(include=['float']).columns:
            # Downcast floats to smallest possible type
            result[col] = pd.to_numeric(result[col], downcast='float')
        
        # Optimize object columns (strings)
        for col in result.select_dtypes(include=['object']).columns:
            # Convert to category if fewer than 50% unique values
            num_unique = len(result[col].unique())
            num_total = len(result[col])
            if num_unique / num_total < 0.5:
                result[col] = result[col].astype('category')
        
        return result
    
    @lru_cache(maxsize=128)
    def calculate_technical_indicators(self, symbol: str, timeframe: str = '1D', limit: int = 100) -> Dict[str, Any]:
        """
        Calculate technical indicators with caching
        
        Args:
            symbol: Stock symbol
            timeframe: Bar timeframe
            limit: Maximum number of bars
            
        Returns:
            Dictionary of technical indicators
        """
        # Get bars
        bars = self.get_bars_cached(symbol, timeframe, limit)
        
        # Convert to DataFrame
        if not bars:
            return {}
            
        df = pd.DataFrame(bars)
        
        # Calculate indicators
        indicators = {}
        
        # Simple Moving Averages
        if len(df) >= 20:
            indicators['sma_20'] = df['close'].rolling(window=20).mean().iloc[-1]
        if len(df) >= 50:
            indicators['sma_50'] = df['close'].rolling(window=50).mean().iloc[-1]
        if len(df) >= 200:
            indicators['sma_200'] = df['close'].rolling(window=200).mean().iloc[-1]
        
        # Exponential Moving Averages
        if len(df) >= 12:
            indicators['ema_12'] = df['close'].ewm(span=12).mean().iloc[-1]
        if len(df) >= 26:
            indicators['ema_26'] = df['close'].ewm(span=26).mean().iloc[-1]
        
        # MACD
        if 'ema_12' in indicators and 'ema_26' in indicators:
            indicators['macd'] = indicators['ema_12'] - indicators['ema_26']
        
        # RSI (14-period)
        if len(df) >= 14:
            delta = df['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=14).mean()
            loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
            rs = gain / loss
            indicators['rsi_14'] = 100 - (100 / (1 + rs.iloc[-1]))
        
        # Bollinger Bands (20-period, 2 standard deviations)
        if len(df) >= 20:
            sma_20 = df['close'].rolling(window=20).mean()
            std_20 = df['close'].rolling(window=20).std()
            indicators['bb_upper'] = (sma_20 + (std_20 * 2)).iloc[-1]
            indicators['bb_middle'] = sma_20.iloc[-1]
            indicators['bb_lower'] = (sma_20 - (std_20 * 2)).iloc[-1]
        
        # Average True Range (14-period)
        if len(df) >= 14:
            high_low = df['high'] - df['low']
            high_close = (df['high'] - df['close'].shift()).abs()
            low_close = (df['low'] - df['close'].shift()).abs()
            ranges = pd.concat([high_low, high_close, low_close], axis=1)
            true_range = ranges.max(axis=1)
            indicators['atr_14'] = true_range.rolling(window=14).mean().iloc[-1]
        
        return indicators
    
    def calculate_indicators_parallel(self, symbols: List[str], timeframe: str = '1D', limit: int = 100) -> Dict[str, Dict[str, Any]]:
        """
        Calculate technical indicators for multiple symbols in parallel
        
        Args:
            symbols: List of stock symbols
            timeframe: Bar timeframe
            limit: Maximum number of bars
            
        Returns:
            Dictionary of indicators by symbol
        """
        # Define worker function
        def calculate_indicators_worker(symbol):
            try:
                return symbol, self.calculate_technical_indicators(symbol, timeframe, limit)
            except Exception as e:
                logger.error(f"Error calculating indicators for {symbol}: {e}")
                return symbol, {}
        
        # Submit tasks to thread pool
        futures = [self.thread_pool.submit(calculate_indicators_worker, symbol) for symbol in symbols]
        
        # Collect results
        results = {}
        for future in concurrent.futures.as_completed(futures):
            symbol, indicators = future.result()
            results[symbol] = indicators
        
        return results
    
    def shutdown(self):
        """Shutdown thread pool"""
        self.thread_pool.shutdown(wait=True)
        logger.info("Performance optimizer shutdown")


class BatchProcessor:
    """
    Batch processor for efficient processing of large datasets.
    """
    
    def __init__(self, batch_size: int = 100):
        """
        Initialize batch processor
        
        Args:
            batch_size: Size of each batch
        """
        self.batch_size = batch_size
    
    def process_in_batches(self, items: List[Any], processor_func: Callable[[List[Any]], List[Any]]) -> List[Any]:
        """
        Process items in batches
        
        Args:
            items: List of items to process
            processor_func: Function to process each batch
            
        Returns:
            List of processed items
        """
        results = []
        
        # Process in batches
        for i in range(0, len(items), self.batch_size):
            batch = items[i:i + self.batch_size]
            batch_results = processor_func(batch)
            results.extend(batch_results)
        
        return results


class SignalPrioritizer:
    """
    Signal prioritizer for high-frequency trading.
    Efficiently prioritizes signals based on various factors.
    """
    
    def __init__(self, optimizer: PerformanceOptimizer):
        """
        Initialize signal prioritizer
        
        Args:
            optimizer: Performance optimizer
        """
        self.optimizer = optimizer
        
        # Signal scoring weights
        self.weights = {
            'confidence': 0.4,
            'type_priority': 0.3,
            'market_cap': 0.1,
            'technical': 0.2
        }
    
    def prioritize_signals(self, signals: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Prioritize signals for high-frequency trading
        
        Args:
            signals: List of signals
            limit: Maximum number of signals to return
            
        Returns:
            List of prioritized signals
        """
        if not signals:
            return []
        
        # Extract symbols
        symbols = [s['symbol'] for s in signals]
        
        # Get technical indicators in parallel
        indicators = self.optimizer.calculate_indicators_parallel(symbols)
        
        # Get quotes in parallel
        quotes = self.optimizer.get_quotes_parallel(symbols)
        
        # Score signals
        scored_signals = []
        for signal in signals:
            symbol = signal['symbol']
            
            # Base score from confidence
            confidence = signal.get('confidence', 0.5)
            confidence_score = confidence * self.weights['confidence']
            
            # Score from signal type
            type_priority = signal.get('type_priority', 0.5)
            type_score = type_priority * self.weights['type_priority']
            
            # Score from market cap
            market_cap = signal.get('market_cap', 0)
            market_cap_score = self._get_market_cap_score(market_cap) * self.weights['market_cap']
            
            # Score from technical indicators
            technical_score = self._get_technical_score(symbol, indicators.get(symbol, {}), quotes.get(symbol, {})) * self.weights['technical']
            
            # Calculate total score
            total_score = confidence_score + type_score + market_cap_score + technical_score
            
            # Add score to signal
            signal_copy = signal.copy()
            signal_copy['score'] = total_score
            signal_copy['technical_indicators'] = indicators.get(symbol, {})
            signal_copy['quote'] = quotes.get(symbol, {})
            
            scored_signals.append(signal_copy)
        
        # Sort by score
        scored_signals.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top signals
        return scored_signals[:limit]
    
    def _get_market_cap_score(self, market_cap: float) -> float:
        """
        Get score for market cap
        
        Args:
            market_cap: Market cap in billions
            
        Returns:
            Score between 0 and 1
        """
        if market_cap is None or market_cap == 0:
            return 0.5
            
        # Convert to billions if in raw dollars
        if market_cap > 1e9:
            market_cap = market_cap / 1e9
            
        # Micro-cap: < $300M
        if market_cap < 0.3:
            return 0.3
        # Small-cap: $300M - $2B
        elif market_cap < 2:
            return 0.7
        # Mid-cap: $2B - $10B (preferred)
        elif market_cap < 10:
            return 1.0
        # Large-cap: $10B - $100B
        elif market_cap < 100:
            return 0.8
        # Mega-cap: > $100B
        else:
            return 0.6
    
    def _get_technical_score(self, symbol: str, indicators: Dict[str, Any], quote: Dict[str, Any]) -> float:
        """
        Get score from technical indicators
        
        Args:
            symbol: Stock symbol
            indicators: Technical indicators
            quote: Latest quote
            
        Returns:
            Score between 0 and 1
        """
        if not indicators or not quote:
            return 0.5
        
        score_components = []
        
        # Current price
        current_price = quote.get('ask_price', 0)
        if current_price == 0:
            return 0.5
        
        # Trend following indicators
        if 'sma_20' in indicators and 'sma_50' in indicators:
            # Price above moving averages
            if current_price > indicators['sma_20'] > indicators['sma_50']:
                score_components.append(0.8)  # Strong uptrend
            elif current_price > indicators['sma_20'] and indicators['sma_20'] < indicators['sma_50']:
                score_components.append(0.6)  # Potential reversal up
            elif current_price < indicators['sma_20'] and indicators['sma_20'] > indicators['sma_50']:
                score_components.append(0.4)  # Potential reversal down
            elif current_price < indicators['sma_20'] < indicators['sma_50']:
                score_components.append(0.2)  # Strong downtrend
            else:
                score_components.append(0.5)  # Neutral
        
        # MACD
        if 'macd' in indicators:
            if indicators['macd'] > 0:
                score_components.append(0.7)  # Bullish
            else:
                score_components.append(0.3)  # Bearish
        
        # RSI
        if 'rsi_14' in indicators:
            rsi = indicators['rsi_14']
            if rsi < 30:
                score_components.append(0.8)  # Oversold, potential buy
            elif rsi > 70:
                score_components.append(0.2)  # Overbought, potential sell
            else:
                score_components.append(0.5)  # Neutral
        
        # Bollinger Bands
        if 'bb_upper' in indicators and 'bb_lower' in indicators:
            if current_price > indicators['bb_upper']:
                score_components.append(0.2)  # Overbought
            elif current_price < indicators['bb_lower']:
                score_components.append(0.8)  # Oversold
            else:
                score_components.append(0.5)  # Within bands
        
        # Calculate average score
        if score_components:
            return sum(score_components) / len(score_components)
        else:
            return 0.5
