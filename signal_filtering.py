"""
Signal Filtering Module for Insider Trading Application

This module provides advanced filtering capabilities for trading signals.
"""
import logging
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime, timedelta
from pydantic import BaseModel, Field

# Configure logging
logger = logging.getLogger("signal_filtering")

# Models
class DateRangeFilter(BaseModel):
    """Date range filter"""
    start_date: Optional[datetime] = Field(None, description="Start date")
    end_date: Optional[datetime] = Field(None, description="End date")
    last_n_days: Optional[int] = Field(None, description="Last N days")

class ConfidenceFilter(BaseModel):
    """Confidence filter"""
    min_confidence: float = Field(0.0, description="Minimum confidence", ge=0.0, le=1.0)
    max_confidence: float = Field(1.0, description="Maximum confidence", ge=0.0, le=1.0)

class PerformanceFilter(BaseModel):
    """Performance filter"""
    min_pnl: Optional[float] = Field(None, description="Minimum P&L percentage")
    max_pnl: Optional[float] = Field(None, description="Maximum P&L percentage")
    profitable_only: bool = Field(False, description="Show only profitable signals")

class SignalTypeFilter(BaseModel):
    """Signal type filter"""
    types: List[str] = Field([], description="Signal types to include")
    exclude_types: List[str] = Field([], description="Signal types to exclude")

class DirectionFilter(BaseModel):
    """Direction filter"""
    directions: List[str] = Field([], description="Directions to include (BUY, SELL)")

class SymbolFilter(BaseModel):
    """Symbol filter"""
    symbols: List[str] = Field([], description="Symbols to include")
    exclude_symbols: List[str] = Field([], description="Symbols to exclude")
    sectors: List[str] = Field([], description="Sectors to include")
    exclude_sectors: List[str] = Field([], description="Sectors to exclude")

class SignalFilterConfig(BaseModel):
    """Signal filter configuration"""
    date_range: Optional[DateRangeFilter] = Field(None, description="Date range filter")
    confidence: Optional[ConfidenceFilter] = Field(None, description="Confidence filter")
    performance: Optional[PerformanceFilter] = Field(None, description="Performance filter")
    signal_type: Optional[SignalTypeFilter] = Field(None, description="Signal type filter")
    direction: Optional[DirectionFilter] = Field(None, description="Direction filter")
    symbol: Optional[SymbolFilter] = Field(None, description="Symbol filter")
    limit: int = Field(100, description="Maximum number of signals to return")
    offset: int = Field(0, description="Offset for pagination")
    sort_by: str = Field("date", description="Field to sort by")
    sort_direction: str = Field("desc", description="Sort direction (asc, desc)")

class SignalFilter:
    """Signal filter for trading signals"""
    
    def __init__(self, config: Optional[SignalFilterConfig] = None):
        """Initialize signal filter"""
        self.config = config or SignalFilterConfig()
    
    def apply_filters(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply filters to signals
        
        Args:
            signals: List of signals
            
        Returns:
            Filtered signals
        """
        filtered_signals = signals
        
        # Apply date range filter
        if self.config.date_range:
            filtered_signals = self._apply_date_range_filter(filtered_signals)
        
        # Apply confidence filter
        if self.config.confidence:
            filtered_signals = self._apply_confidence_filter(filtered_signals)
        
        # Apply performance filter
        if self.config.performance:
            filtered_signals = self._apply_performance_filter(filtered_signals)
        
        # Apply signal type filter
        if self.config.signal_type:
            filtered_signals = self._apply_signal_type_filter(filtered_signals)
        
        # Apply direction filter
        if self.config.direction:
            filtered_signals = self._apply_direction_filter(filtered_signals)
        
        # Apply symbol filter
        if self.config.symbol:
            filtered_signals = self._apply_symbol_filter(filtered_signals)
        
        # Sort signals
        filtered_signals = self._sort_signals(filtered_signals)
        
        # Apply pagination
        filtered_signals = self._apply_pagination(filtered_signals)
        
        return filtered_signals
    
    def _apply_date_range_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply date range filter"""
        if not self.config.date_range:
            return signals
        
        # Calculate start date if last_n_days is specified
        start_date = self.config.date_range.start_date
        if self.config.date_range.last_n_days:
            start_date = datetime.now() - timedelta(days=self.config.date_range.last_n_days)
        
        # Apply start date filter
        if start_date:
            signals = [
                signal for signal in signals
                if self._get_signal_date(signal) >= start_date
            ]
        
        # Apply end date filter
        if self.config.date_range.end_date:
            signals = [
                signal for signal in signals
                if self._get_signal_date(signal) <= self.config.date_range.end_date
            ]
        
        return signals
    
    def _apply_confidence_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply confidence filter"""
        if not self.config.confidence:
            return signals
        
        return [
            signal for signal in signals
            if self.config.confidence.min_confidence <= self._get_signal_confidence(signal) <= self.config.confidence.max_confidence
        ]
    
    def _apply_performance_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply performance filter"""
        if not self.config.performance:
            return signals
        
        filtered_signals = signals
        
        # Apply min P&L filter
        if self.config.performance.min_pnl is not None:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_pnl(signal) >= self.config.performance.min_pnl
            ]
        
        # Apply max P&L filter
        if self.config.performance.max_pnl is not None:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_pnl(signal) <= self.config.performance.max_pnl
            ]
        
        # Apply profitable only filter
        if self.config.performance.profitable_only:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_pnl(signal) > 0
            ]
        
        return filtered_signals
    
    def _apply_signal_type_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply signal type filter"""
        if not self.config.signal_type:
            return signals
        
        filtered_signals = signals
        
        # Apply include types filter
        if self.config.signal_type.types:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_type(signal) in self.config.signal_type.types
            ]
        
        # Apply exclude types filter
        if self.config.signal_type.exclude_types:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_type(signal) not in self.config.signal_type.exclude_types
            ]
        
        return filtered_signals
    
    def _apply_direction_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply direction filter"""
        if not self.config.direction or not self.config.direction.directions:
            return signals
        
        return [
            signal for signal in signals
            if self._get_signal_direction(signal) in self.config.direction.directions
        ]
    
    def _apply_symbol_filter(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply symbol filter"""
        if not self.config.symbol:
            return signals
        
        filtered_signals = signals
        
        # Apply include symbols filter
        if self.config.symbol.symbols:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_symbol(signal) in self.config.symbol.symbols
            ]
        
        # Apply exclude symbols filter
        if self.config.symbol.exclude_symbols:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_symbol(signal) not in self.config.symbol.exclude_symbols
            ]
        
        # Apply include sectors filter
        if self.config.symbol.sectors:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_sector(signal) in self.config.symbol.sectors
            ]
        
        # Apply exclude sectors filter
        if self.config.symbol.exclude_sectors:
            filtered_signals = [
                signal for signal in filtered_signals
                if self._get_signal_sector(signal) not in self.config.symbol.exclude_sectors
            ]
        
        return filtered_signals
    
    def _sort_signals(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort signals"""
        sort_key = self._get_sort_key_function()
        reverse = self.config.sort_direction.lower() == "desc"
        
        return sorted(signals, key=sort_key, reverse=reverse)
    
    def _apply_pagination(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply pagination"""
        start = self.config.offset
        end = start + self.config.limit
        
        return signals[start:end]
    
    def _get_sort_key_function(self) -> Callable:
        """Get sort key function"""
        sort_by = self.config.sort_by.lower()
        
        if sort_by == "date":
            return self._get_signal_date
        elif sort_by == "confidence":
            return self._get_signal_confidence
        elif sort_by == "pnl":
            return self._get_signal_pnl
        elif sort_by == "symbol":
            return self._get_signal_symbol
        else:
            # Default to date
            return self._get_signal_date
    
    def _get_signal_date(self, signal: Dict[str, Any]) -> datetime:
        """Get signal date"""
        date_str = signal.get("date", signal.get("timestamp", None))
        
        if isinstance(date_str, str):
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            except ValueError:
                logger.warning(f"Invalid date format: {date_str}")
        
        return datetime.now()
    
    def _get_signal_confidence(self, signal: Dict[str, Any]) -> float:
        """Get signal confidence"""
        return float(signal.get("confidence", 0.0))
    
    def _get_signal_pnl(self, signal: Dict[str, Any]) -> float:
        """Get signal P&L"""
        return float(signal.get("pnl", signal.get("p_l", signal.get("profit_loss", 0.0))))
    
    def _get_signal_type(self, signal: Dict[str, Any]) -> str:
        """Get signal type"""
        return str(signal.get("type", signal.get("signal_type", ""))).lower()
    
    def _get_signal_direction(self, signal: Dict[str, Any]) -> str:
        """Get signal direction"""
        return str(signal.get("direction", signal.get("signal_type", ""))).upper()
    
    def _get_signal_symbol(self, signal: Dict[str, Any]) -> str:
        """Get signal symbol"""
        return str(signal.get("symbol", "")).upper()
    
    def _get_signal_sector(self, signal: Dict[str, Any]) -> str:
        """Get signal sector"""
        return str(signal.get("sector", "")).lower()

# Factory function to create signal filter
def create_signal_filter(filter_params: Dict[str, Any]) -> SignalFilter:
    """
    Create signal filter from parameters
    
    Args:
        filter_params: Filter parameters
        
    Returns:
        Signal filter
    """
    # Extract date range parameters
    date_range = None
    if any(key in filter_params for key in ["start_date", "end_date", "last_n_days"]):
        date_range = DateRangeFilter(
            start_date=filter_params.get("start_date"),
            end_date=filter_params.get("end_date"),
            last_n_days=filter_params.get("last_n_days")
        )
    
    # Extract confidence parameters
    confidence = None
    if any(key in filter_params for key in ["min_confidence", "max_confidence"]):
        confidence = ConfidenceFilter(
            min_confidence=filter_params.get("min_confidence", 0.0),
            max_confidence=filter_params.get("max_confidence", 1.0)
        )
    
    # Extract performance parameters
    performance = None
    if any(key in filter_params for key in ["min_pnl", "max_pnl", "profitable_only"]):
        performance = PerformanceFilter(
            min_pnl=filter_params.get("min_pnl"),
            max_pnl=filter_params.get("max_pnl"),
            profitable_only=filter_params.get("profitable_only", False)
        )
    
    # Extract signal type parameters
    signal_type = None
    if any(key in filter_params for key in ["types", "exclude_types"]):
        signal_type = SignalTypeFilter(
            types=filter_params.get("types", []),
            exclude_types=filter_params.get("exclude_types", [])
        )
    
    # Extract direction parameters
    direction = None
    if "directions" in filter_params:
        direction = DirectionFilter(
            directions=filter_params.get("directions", [])
        )
    
    # Extract symbol parameters
    symbol = None
    if any(key in filter_params for key in ["symbols", "exclude_symbols", "sectors", "exclude_sectors"]):
        symbol = SymbolFilter(
            symbols=filter_params.get("symbols", []),
            exclude_symbols=filter_params.get("exclude_symbols", []),
            sectors=filter_params.get("sectors", []),
            exclude_sectors=filter_params.get("exclude_sectors", [])
        )
    
    # Create config
    config = SignalFilterConfig(
        date_range=date_range,
        confidence=confidence,
        performance=performance,
        signal_type=signal_type,
        direction=direction,
        symbol=symbol,
        limit=filter_params.get("limit", 100),
        offset=filter_params.get("offset", 0),
        sort_by=filter_params.get("sort_by", "date"),
        sort_direction=filter_params.get("sort_direction", "desc")
    )
    
    return SignalFilter(config)
