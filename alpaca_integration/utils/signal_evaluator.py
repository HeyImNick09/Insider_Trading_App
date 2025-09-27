"""
SignalEvaluator class for filtering and ranking insider trading signals.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
import numpy as np

from ..models.signal import TradingSignal
from ..config import settings

logger = logging.getLogger(__name__)

class SignalEvaluator:
    """
    Evaluates, filters, and ranks trading signals based on various criteria.
    Implements professional-grade signal selection algorithm with confidence scoring.
    """
    
    def __init__(
        self,
        min_confidence: float = None,
        min_signal_age_minutes: int = None,
        max_signal_age_hours: int = None,
        preferred_signal_types: List[str] = None,
        sector_exposure_limit: float = None,
        max_signals_per_sector: int = None
    ):
        """
        Initialize signal evaluator
        
        Args:
            min_confidence: Minimum confidence threshold for signals (0-1)
            min_signal_age_minutes: Minimum age of signal in minutes before trading
            max_signal_age_hours: Maximum age of signal in hours to consider
            preferred_signal_types: List of preferred signal types in order of priority
            sector_exposure_limit: Maximum exposure per sector (0-1)
            max_signals_per_sector: Maximum number of signals per sector
        """
        # Load settings with defaults
        self.min_confidence = min_confidence or settings.MIN_CONFIDENCE
        self.min_signal_age_minutes = min_signal_age_minutes or settings.MIN_SIGNAL_AGE_MINUTES
        self.max_signal_age_hours = max_signal_age_hours or settings.MAX_SIGNAL_AGE_HOURS
        self.preferred_signal_types = preferred_signal_types or settings.PREFERRED_SIGNAL_TYPES
        self.sector_exposure_limit = sector_exposure_limit or settings.MAX_SECTOR_EXPOSURE
        self.max_signals_per_sector = max_signals_per_sector or 3
        
        logger.info(f"Initialized signal evaluator with min confidence: {self.min_confidence}")
    
    def filter_signals(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter signals based on criteria
        
        Args:
            signals: List of signals from the signals page
            
        Returns:
            Filtered list of signals
        """
        now = datetime.now()
        filtered_signals = []
        
        for signal_dict in signals:
            # Convert to TradingSignal if it's a dict
            if isinstance(signal_dict, dict):
                try:
                    # Handle different date formats
                    if 'generated_at' in signal_dict:
                        generated_time = self._parse_datetime(signal_dict['generated_at'])
                    elif 'generated' in signal_dict:
                        generated_time = self._parse_time_ago(signal_dict['generated'])
                    else:
                        # Default to current time if no timestamp
                        generated_time = now
                    
                    # Update the dict with parsed time
                    signal_dict['generated_at'] = generated_time
                    
                    # Parse confidence
                    if 'confidence' in signal_dict:
                        signal_dict['confidence'] = self._parse_confidence(signal_dict['confidence'])
                    
                    # Create TradingSignal object
                    signal = TradingSignal(**signal_dict)
                except Exception as e:
                    logger.warning(f"Error parsing signal: {e}")
                    continue
            else:
                signal = signal_dict
            
            # Skip if signal is too old
            age_hours = signal.get_age_hours()
            if age_hours > self.max_signal_age_hours:
                logger.debug(f"Signal {signal.id} for {signal.symbol} is too old: {age_hours} hours")
                continue
                
            # Skip if signal is too new (needs time to validate)
            age_minutes = signal.get_age_minutes()
            if age_minutes < self.min_signal_age_minutes:
                logger.debug(f"Signal {signal.id} for {signal.symbol} is too new: {age_minutes} minutes")
                continue
            
            # Skip if confidence is too low
            if signal.confidence < self.min_confidence:
                logger.debug(f"Signal {signal.id} for {signal.symbol} has low confidence: {signal.confidence}")
                continue
            
            # Skip if expired
            if signal.is_expired():
                logger.debug(f"Signal {signal.id} for {signal.symbol} is expired")
                continue
            
            # Add to filtered signals
            filtered_signals.append(signal.to_dict())
        
        logger.info(f"Filtered {len(signals)} signals to {len(filtered_signals)} valid signals")
        return filtered_signals
    
    def rank_signals(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank signals by priority
        
        Args:
            signals: List of filtered signals
            
        Returns:
            Ranked list of signals
        """
        if not signals:
            return []
            
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(signals)
        
        # Add priority score based on signal type
        if 'signal_type' in df.columns:
            df['type_priority'] = df['signal_type'].apply(
                lambda x: self._get_type_priority(x)
            )
        else:
            df['type_priority'] = 0.5  # Default if no signal type
        
        # Add confidence score
        if 'confidence' in df.columns:
            df['confidence_score'] = df['confidence']
        else:
            df['confidence_score'] = 0.5  # Default if no confidence
        
        # Add age score (fresher signals get higher score)
        if 'age_hours' in df.columns:
            max_age = self.max_signal_age_hours
            df['age_score'] = 1 - (df['age_hours'] / max_age)
        else:
            df['age_score'] = 0.5  # Default if no age
        
        # Add market cap score (prefer mid-cap)
        if 'market_cap' in df.columns and df['market_cap'].notna().any():
            df['market_cap_score'] = df['market_cap'].apply(self._get_market_cap_score)
        else:
            df['market_cap_score'] = 0.5  # Default if no market cap
        
        # Calculate overall score with weighted components
        df['score'] = (
            df['confidence_score'] * 0.4 +  # Confidence is most important
            df['type_priority'] * 0.3 +     # Signal type is second most important
            df['age_score'] * 0.2 +         # Age is third most important
            df['market_cap_score'] * 0.1    # Market cap is least important
        )
        
        # Sort by score descending
        df = df.sort_values('score', ascending=False)
        
        return df.to_dict('records')
    
    def get_best_signals(
        self, 
        signals: List[Dict[str, Any]], 
        limit: int = 5,
        current_positions: List[str] = None,
        portfolio_value: float = None
    ) -> List[Dict[str, Any]]:
        """
        Get best signals for trading with sector diversification
        
        Args:
            signals: List of all signals
            limit: Maximum number of signals to return
            current_positions: List of symbols with existing positions
            portfolio_value: Current portfolio value for sector exposure calculation
            
        Returns:
            List of best signals for trading
        """
        # Filter and rank signals
        filtered_signals = self.filter_signals(signals)
        ranked_signals = self.rank_signals(filtered_signals)
        
        # Skip symbols with existing positions
        if current_positions:
            ranked_signals = [s for s in ranked_signals if s['symbol'] not in current_positions]
        
        # Apply sector diversification
        diversified_signals = self._apply_sector_diversification(ranked_signals, portfolio_value)
        
        return diversified_signals[:limit]
    
    def _apply_sector_diversification(
        self, 
        signals: List[Dict[str, Any]], 
        portfolio_value: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Apply sector diversification to signals
        
        Args:
            signals: List of ranked signals
            portfolio_value: Current portfolio value
            
        Returns:
            List of signals with sector diversification applied
        """
        if not signals:
            return []
            
        # Group by sector
        sector_groups = {}
        for signal in signals:
            sector = signal.get('sector', 'Unknown')
            if sector not in sector_groups:
                sector_groups[sector] = []
            sector_groups[sector].append(signal)
        
        # Apply sector limits
        diversified_signals = []
        for sector, sector_signals in sector_groups.items():
            # Sort by score within sector
            sector_signals.sort(key=lambda x: x.get('score', 0), reverse=True)
            
            # Limit signals per sector
            sector_signals = sector_signals[:self.max_signals_per_sector]
            
            # Add to diversified signals
            diversified_signals.extend(sector_signals)
        
        # Re-sort by overall score
        diversified_signals.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        return diversified_signals
    
    def _parse_time_ago(self, time_ago_str: str) -> datetime:
        """Parse time ago string to datetime"""
        now = datetime.now()
        
        if not time_ago_str or not isinstance(time_ago_str, str):
            return now
        
        try:
            # Parse strings like "2 hours ago", "5 minutes ago"
            parts = time_ago_str.split()
            if len(parts) >= 2:
                try:
                    value = int(parts[0])
                    unit = parts[1].lower()
                    
                    if 'hour' in unit:
                        return now - timedelta(hours=value)
                    elif 'minute' in unit:
                        return now - timedelta(minutes=value)
                    elif 'day' in unit:
                        return now - timedelta(days=value)
                    elif 'second' in unit:
                        return now - timedelta(seconds=value)
                    elif 'week' in unit:
                        return now - timedelta(weeks=value)
                    elif 'month' in unit:
                        return now - timedelta(days=value * 30)  # Approximate
                except ValueError:
                    pass
            
            return now
        except Exception as e:
            logger.warning(f"Error parsing time ago string '{time_ago_str}': {e}")
            return now
    
    def _parse_datetime(self, dt_str: str) -> datetime:
        """Parse datetime string to datetime object"""
        if isinstance(dt_str, datetime):
            return dt_str
            
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        except Exception:
            try:
                # Try different formats
                for fmt in [
                    '%Y-%m-%dT%H:%M:%S.%fZ',
                    '%Y-%m-%dT%H:%M:%SZ',
                    '%Y-%m-%d %H:%M:%S',
                    '%Y-%m-%d'
                ]:
                    try:
                        return datetime.strptime(dt_str, fmt)
                    except ValueError:
                        continue
            except Exception:
                pass
        
        logger.warning(f"Could not parse datetime string: {dt_str}")
        return datetime.now()
    
    def _parse_confidence(self, confidence) -> float:
        """Parse confidence value to float"""
        if isinstance(confidence, str):
            try:
                # Remove % sign if present
                confidence = confidence.replace('%', '')
                return float(confidence) / 100.0
            except ValueError:
                return 0.0
        elif isinstance(confidence, (int, float)):
            # Normalize to 0-1 range if needed
            if confidence > 1:
                return confidence / 100.0
            return confidence
        return 0.0
    
    def _get_type_priority(self, signal_type: str) -> float:
        """Get priority score for signal type"""
        try:
            # Higher index = lower priority
            index = self.preferred_signal_types.index(signal_type)
            # Convert to 0-1 scale (inverted)
            return 1.0 - (index / len(self.preferred_signal_types))
        except (ValueError, IndexError):
            # Not in preferred list
            return 0.0
    
    def _get_market_cap_score(self, market_cap: float) -> float:
        """
        Get score for market cap
        Prefers mid-cap stocks (between $2B and $10B)
        """
        if market_cap is None or pd.isna(market_cap):
            return 0.5
            
        # Convert to billions
        if market_cap > 1e12:  # If in raw dollars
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
    
    def calculate_position_size(
        self,
        signal: Dict[str, Any],
        portfolio_value: float,
        max_position_size: float = None,
        volatility: Optional[float] = None
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculate position size based on signal confidence, portfolio value, and volatility
        
        Args:
            signal: Signal dictionary
            portfolio_value: Current portfolio value
            max_position_size: Maximum position size as fraction of portfolio
            volatility: Stock volatility (optional)
            
        Returns:
            Tuple of (position_size_usd, metadata)
        """
        # Get parameters
        max_position_pct = max_position_size or settings.MAX_POSITION_SIZE
        confidence = signal.get('confidence', 0.7)
        
        # Base position size on confidence
        # Higher confidence = larger position
        confidence_factor = 0.5 + (confidence * 0.5)  # Maps 0-1 to 0.5-1.0
        
        # Adjust for volatility if available
        if volatility:
            # Higher volatility = smaller position
            volatility_factor = 1.0 - min(volatility * 0.5, 0.5)  # Cap at 50% reduction
        else:
            volatility_factor = 1.0
        
        # Calculate position size
        position_size_pct = max_position_pct * confidence_factor * volatility_factor
        position_size_usd = portfolio_value * position_size_pct
        
        # Return position size and metadata
        metadata = {
            'max_position_pct': max_position_pct,
            'confidence': confidence,
            'confidence_factor': confidence_factor,
            'volatility': volatility,
            'volatility_factor': volatility_factor,
            'position_size_pct': position_size_pct
        }
        
        return position_size_usd, metadata
    
    def calculate_risk_parameters(
        self,
        signal: Dict[str, Any],
        current_price: float,
        position_size: float,
        stop_loss_pct: Optional[float] = None,
        take_profit_pct: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Calculate risk management parameters for a trade
        
        Args:
            signal: Signal dictionary
            current_price: Current stock price
            position_size: Position size in USD
            stop_loss_pct: Stop loss percentage (optional)
            take_profit_pct: Take profit percentage (optional)
            
        Returns:
            Dictionary with risk parameters
        """
        # Get parameters
        confidence = signal.get('confidence', 0.7)
        direction = signal.get('direction', 'buy').lower()
        
        # Default risk parameters
        stop_loss = stop_loss_pct or settings.STOP_LOSS_PERCENT
        take_profit = take_profit_pct or settings.TAKE_PROFIT_PERCENT
        
        # Adjust risk parameters based on confidence
        # Higher confidence = tighter stop loss, higher take profit
        adjusted_stop_loss = stop_loss * (1.5 - confidence)  # Lower confidence = wider stop
        adjusted_take_profit = take_profit * confidence  # Higher confidence = higher target
        
        # Calculate price levels
        if direction == 'buy':
            stop_price = round(current_price * (1 - adjusted_stop_loss), 2)
            target_price = round(current_price * (1 + adjusted_take_profit), 2)
            risk_amount = position_size * adjusted_stop_loss
            reward_amount = position_size * adjusted_take_profit
        else:  # sell
            stop_price = round(current_price * (1 + adjusted_stop_loss), 2)
            target_price = round(current_price * (1 - adjusted_take_profit), 2)
            risk_amount = position_size * adjusted_stop_loss
            reward_amount = position_size * adjusted_take_profit
        
        # Calculate risk-reward ratio
        risk_reward_ratio = reward_amount / risk_amount if risk_amount > 0 else 0
        
        # Return risk parameters
        return {
            'direction': direction,
            'current_price': current_price,
            'position_size': position_size,
            'stop_price': stop_price,
            'target_price': target_price,
            'stop_loss_pct': adjusted_stop_loss,
            'take_profit_pct': adjusted_take_profit,
            'risk_amount': risk_amount,
            'reward_amount': reward_amount,
            'risk_reward_ratio': risk_reward_ratio,
            'confidence': confidence
        }
