"""
Signal models for insider trading signals.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


class TradingSignal(BaseModel):
    """
    Model representing a trading signal from the insider trading system.
    """
    id: str
    symbol: str
    company_name: str = Field(..., description="Company name")
    signal_type: str = Field(..., description="Type of signal (e.g., 'Insider Buy', 'Earnings Beat')")
    direction: str = Field(..., description="Trade direction ('buy' or 'sell')")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    generated_at: datetime = Field(default_factory=datetime.now, description="When the signal was generated")
    expiration_at: Optional[datetime] = Field(None, description="When the signal expires")
    source: str = Field(..., description="Source of the signal")
    description: str = Field(..., description="Description of the signal")
    current_price: Optional[float] = Field(None, description="Current price at signal generation")
    target_price: Optional[float] = Field(None, description="Target price")
    stop_price: Optional[float] = Field(None, description="Recommended stop price")
    sector: Optional[str] = Field(None, description="Company sector")
    industry: Optional[str] = Field(None, description="Company industry")
    market_cap: Optional[float] = Field(None, description="Company market cap in USD")
    volume: Optional[int] = Field(None, description="Trading volume")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('direction')
    def validate_direction(cls, v):
        """Validate that direction is either 'buy' or 'sell'."""
        if v.lower() not in ['buy', 'sell']:
            raise ValueError("Direction must be either 'buy' or 'sell'")
        return v.lower()
    
    @validator('confidence')
    def validate_confidence(cls, v):
        """Normalize confidence to 0-1 range if needed."""
        if v > 1.0:
            return v / 100.0
        return v
    
    def is_expired(self) -> bool:
        """Check if the signal has expired."""
        if not self.expiration_at:
            return False
        return datetime.now() > self.expiration_at
    
    def get_age_minutes(self) -> float:
        """Get the age of the signal in minutes."""
        delta = datetime.now() - self.generated_at
        return delta.total_seconds() / 60
    
    def get_age_hours(self) -> float:
        """Get the age of the signal in hours."""
        return self.get_age_minutes() / 60
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'company_name': self.company_name,
            'signal_type': self.signal_type,
            'direction': self.direction,
            'confidence': self.confidence,
            'generated_at': self.generated_at.isoformat(),
            'expiration_at': self.expiration_at.isoformat() if self.expiration_at else None,
            'source': self.source,
            'description': self.description,
            'current_price': self.current_price,
            'target_price': self.target_price,
            'stop_price': self.stop_price,
            'sector': self.sector,
            'industry': self.industry,
            'market_cap': self.market_cap,
            'volume': self.volume,
            'metadata': self.metadata,
            'age_minutes': self.get_age_minutes(),
            'age_hours': self.get_age_hours(),
            'is_expired': self.is_expired()
        }


class SignalPerformance(BaseModel):
    """
    Model for tracking signal performance.
    """
    signal_id: str
    symbol: str
    signal_type: str
    direction: str
    confidence: float
    entry_price: float
    entry_time: datetime
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    profit_loss: Optional[float] = None
    profit_loss_percent: Optional[float] = None
    status: str = "open"  # open, closed, expired
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def close_position(self, exit_price: float, exit_time: Optional[datetime] = None) -> None:
        """Close the position and calculate performance metrics."""
        self.exit_price = exit_price
        self.exit_time = exit_time or datetime.now()
        
        if self.direction == 'buy':
            self.profit_loss = self.exit_price - self.entry_price
        else:  # sell
            self.profit_loss = self.entry_price - self.exit_price
            
        self.profit_loss_percent = (self.profit_loss / self.entry_price) * 100
        self.status = "closed"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'signal_type': self.signal_type,
            'direction': self.direction,
            'confidence': self.confidence,
            'entry_price': self.entry_price,
            'entry_time': self.entry_time.isoformat(),
            'exit_price': self.exit_price,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'profit_loss': self.profit_loss,
            'profit_loss_percent': self.profit_loss_percent,
            'status': self.status,
            'metadata': self.metadata
        }
