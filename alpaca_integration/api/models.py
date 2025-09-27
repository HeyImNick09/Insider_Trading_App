"""
API request and response models.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, validator


class OrderRequest(BaseModel):
    """Order request model."""
    symbol: str = Field(..., description="Stock symbol")
    qty: int = Field(..., description="Quantity of shares")
    side: str = Field(..., description="Order side ('buy' or 'sell')")
    order_type: str = Field("market", description="Order type ('market', 'limit', 'stop', 'stop_limit')")
    time_in_force: str = Field("day", description="Time in force ('day', 'gtc', 'opg', 'cls', 'ioc', 'fok')")
    limit_price: Optional[float] = Field(None, description="Limit price for limit orders")
    stop_price: Optional[float] = Field(None, description="Stop price for stop orders")
    client_order_id: Optional[str] = Field(None, description="Client-specified order ID")
    extended_hours: bool = Field(False, description="Whether to allow trading during extended hours")
    
    @validator('side')
    def validate_side(cls, v):
        """Validate that side is either 'buy' or 'sell'."""
        if v.lower() not in ['buy', 'sell']:
            raise ValueError("Side must be either 'buy' or 'sell'")
        return v.lower()
    
    @validator('order_type')
    def validate_order_type(cls, v):
        """Validate order type."""
        valid_types = ['market', 'limit', 'stop', 'stop_limit']
        if v.lower() not in valid_types:
            raise ValueError(f"Order type must be one of {valid_types}")
        return v.lower()
    
    @validator('time_in_force')
    def validate_time_in_force(cls, v):
        """Validate time in force."""
        valid_tifs = ['day', 'gtc', 'opg', 'cls', 'ioc', 'fok']
        if v.lower() not in valid_tifs:
            raise ValueError(f"Time in force must be one of {valid_tifs}")
        return v.lower()
    
    @validator('limit_price')
    def validate_limit_price(cls, v, values):
        """Validate limit price for limit orders."""
        if 'order_type' in values and values['order_type'] in ['limit', 'stop_limit'] and v is None:
            raise ValueError(f"Limit price is required for {values['order_type']} orders")
        return v
    
    @validator('stop_price')
    def validate_stop_price(cls, v, values):
        """Validate stop price for stop orders."""
        if 'order_type' in values and values['order_type'] in ['stop', 'stop_limit'] and v is None:
            raise ValueError(f"Stop price is required for {values['order_type']} orders")
        return v


class OrderResponse(BaseModel):
    """Order response model."""
    id: str
    client_order_id: str
    symbol: str
    qty: float
    filled_qty: Optional[float] = None
    side: str
    type: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    filled_at: Optional[datetime] = None
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    filled_avg_price: Optional[float] = None


class PositionResponse(BaseModel):
    """Position response model."""
    symbol: str
    qty: float
    avg_entry_price: float
    market_value: float
    cost_basis: float
    unrealized_pl: float
    unrealized_plpc: float
    current_price: float
    lastday_price: float
    change_today: float
    side: str


class AccountResponse(BaseModel):
    """Account response model."""
    id: str
    cash: float
    portfolio_value: float
    equity: float
    buying_power: float
    initial_margin: float
    maintenance_margin: float
    status: str
    trading_blocked: bool
    transfers_blocked: bool
    account_blocked: bool
    created_at: datetime
    shorting_enabled: bool
    long_market_value: float
    short_market_value: float
    equity_change_today: float
    equity_change_pct: float


class PerformanceResponse(BaseModel):
    """Performance response model."""
    total_return: float
    daily_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    avg_profit: float
    avg_loss: float
    avg_profit_loss_ratio: float
    equity: List[float]
    timestamps: List[int]


class SignalPerformanceResponse(BaseModel):
    """Signal performance response model."""
    signal_type: str
    count: int
    win_rate: float
    avg_return: float
    max_return: float
    min_return: float
    sharpe_ratio: float
    profit_factor: float


class SectorPerformanceResponse(BaseModel):
    """Sector performance response model."""
    sector: str
    count: int
    win_rate: float
    avg_return: float
    total_profit_loss: float
    weight: float


class TradeHistoryResponse(BaseModel):
    """Trade history response model."""
    id: str
    symbol: str
    side: str
    qty: int
    entry_price: float
    exit_price: Optional[float] = None
    entry_time: datetime
    exit_time: Optional[datetime] = None
    profit_loss: Optional[float] = None
    profit_loss_pct: Optional[float] = None
    signal_type: str
    confidence: float
    holding_period_days: int


class StatusResponse(BaseModel):
    """Status response model."""
    status: str
    account_id: Optional[str] = None
    cash: Optional[float] = None
    portfolio_value: Optional[float] = None
    trading_enabled: Optional[bool] = None
    message: Optional[str] = None


class AutoTradingStatusResponse(BaseModel):
    """Auto trading status response model."""
    status: str
    running: bool
    circuit_breaker_triggered: bool
    last_check_time: Optional[str] = None
    daily_starting_value: Optional[float] = None
    processed_signals_count: int
    max_positions: int
    max_position_size: float


class SignalRequest(BaseModel):
    """Signal request model."""
    id: str = Field(..., description="Unique signal ID")
    symbol: str = Field(..., description="Stock symbol")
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


class SignalResponse(BaseModel):
    """Signal response model."""
    id: str
    symbol: str
    signal_type: str
    direction: str
    confidence: float
    generated_at: datetime
    status: str
    message: Optional[str] = None
