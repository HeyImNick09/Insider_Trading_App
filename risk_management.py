"""
Risk Management Module for Insider Trading Application

This module provides professional-grade risk management features for trading signals.
"""
import logging
import math
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from pydantic import BaseModel, Field

# Configure logging
logger = logging.getLogger("risk_management")

# Models
class PositionSizingConfig(BaseModel):
    """Position sizing configuration"""
    max_position_size: float = Field(0.05, description="Maximum position size as percentage of portfolio")
    min_position_size: float = Field(0.01, description="Minimum position size as percentage of portfolio")
    confidence_scaling: bool = Field(True, description="Scale position size by signal confidence")
    volatility_scaling: bool = Field(True, description="Scale position size by volatility")
    max_sector_exposure: float = Field(0.20, description="Maximum sector exposure as percentage of portfolio")
    max_single_stock_exposure: float = Field(0.10, description="Maximum single stock exposure")

class StopLossConfig(BaseModel):
    """Stop loss configuration"""
    enable_stop_loss: bool = Field(True, description="Enable stop loss")
    fixed_percentage: Optional[float] = Field(None, description="Fixed percentage stop loss")
    atr_multiplier: Optional[float] = Field(2.0, description="ATR multiplier for stop loss")
    confidence_adjustment: bool = Field(True, description="Adjust stop loss based on confidence")
    trailing_stop: bool = Field(False, description="Enable trailing stop")
    trailing_percentage: Optional[float] = Field(None, description="Trailing stop percentage")

class TakeProfitConfig(BaseModel):
    """Take profit configuration"""
    enable_take_profit: bool = Field(True, description="Enable take profit")
    fixed_percentage: Optional[float] = Field(None, description="Fixed percentage take profit")
    risk_reward_ratio: Optional[float] = Field(2.0, description="Risk-reward ratio")
    confidence_adjustment: bool = Field(True, description="Adjust take profit based on confidence")

class CircuitBreakerConfig(BaseModel):
    """Circuit breaker configuration"""
    enable_circuit_breaker: bool = Field(True, description="Enable circuit breaker")
    daily_loss_limit: float = Field(0.03, description="Daily loss limit as percentage of portfolio")
    weekly_loss_limit: float = Field(0.07, description="Weekly loss limit as percentage of portfolio")
    monthly_loss_limit: float = Field(0.15, description="Monthly loss limit as percentage of portfolio")
    consecutive_loss_limit: int = Field(3, description="Maximum consecutive losing trades")

class RiskManagementConfig(BaseModel):
    """Risk management configuration"""
    position_sizing: PositionSizingConfig = Field(default_factory=PositionSizingConfig)
    stop_loss: StopLossConfig = Field(default_factory=StopLossConfig)
    take_profit: TakeProfitConfig = Field(default_factory=TakeProfitConfig)
    circuit_breaker: CircuitBreakerConfig = Field(default_factory=CircuitBreakerConfig)
    risk_profile: str = Field("moderate", description="Risk profile (conservative/moderate/aggressive)")

class RiskManager:
    """Risk manager for trading signals"""
    
    def __init__(self, config: Optional[RiskManagementConfig] = None):
        """Initialize risk manager"""
        self.config = config or RiskManagementConfig()
        self.trade_history = []
        self.sector_exposure = {}
        self.stock_exposure = {}
        self.daily_pnl = 0.0
        self.weekly_pnl = 0.0
        self.monthly_pnl = 0.0
        self.consecutive_losses = 0
        
    def calculate_position_size(
        self, 
        signal_confidence: float, 
        volatility: float, 
        sector: str, 
        symbol: str, 
        account_value: float
    ) -> float:
        """
        Calculate position size based on signal confidence, volatility, and exposure limits
        
        Args:
            signal_confidence: Signal confidence (0.0-1.0)
            volatility: Stock volatility (e.g., ATR as percentage)
            sector: Stock sector
            symbol: Stock symbol
            account_value: Account value
            
        Returns:
            Position size as percentage of account
        """
        # Base position size from config
        position_size = self.config.position_sizing.max_position_size
        
        # Scale by confidence if enabled
        if self.config.position_sizing.confidence_scaling:
            position_size *= signal_confidence
        
        # Scale by volatility if enabled
        if self.config.position_sizing.volatility_scaling:
            # Inverse relationship with volatility
            vol_factor = 1.0 / (1.0 + volatility)
            position_size *= vol_factor
        
        # Check sector exposure limit
        current_sector_exposure = self.sector_exposure.get(sector, 0.0)
        if current_sector_exposure + position_size > self.config.position_sizing.max_sector_exposure:
            position_size = max(
                0.0, 
                self.config.position_sizing.max_sector_exposure - current_sector_exposure
            )
        
        # Check single stock exposure limit
        current_stock_exposure = self.stock_exposure.get(symbol, 0.0)
        if current_stock_exposure + position_size > self.config.position_sizing.max_single_stock_exposure:
            position_size = max(
                0.0,
                self.config.position_sizing.max_single_stock_exposure - current_stock_exposure
            )
        
        # Ensure position size is within limits
        position_size = max(
            self.config.position_sizing.min_position_size,
            min(position_size, self.config.position_sizing.max_position_size)
        )
        
        # Convert to absolute value
        absolute_position = position_size * account_value
        
        return absolute_position
    
    def calculate_stop_loss(
        self, 
        entry_price: float, 
        signal_confidence: float, 
        atr: Optional[float] = None
    ) -> float:
        """
        Calculate stop loss price
        
        Args:
            entry_price: Entry price
            signal_confidence: Signal confidence (0.0-1.0)
            atr: Average True Range (optional)
            
        Returns:
            Stop loss price
        """
        if not self.config.stop_loss.enable_stop_loss:
            return 0.0
        
        stop_percentage = 0.0
        
        # Fixed percentage stop loss
        if self.config.stop_loss.fixed_percentage is not None:
            stop_percentage = self.config.stop_loss.fixed_percentage
        
        # ATR-based stop loss
        elif atr is not None and self.config.stop_loss.atr_multiplier is not None:
            stop_percentage = atr * self.config.stop_loss.atr_multiplier / entry_price
        
        # Default stop loss (3%)
        else:
            stop_percentage = 0.03
        
        # Adjust based on confidence if enabled
        if self.config.stop_loss.confidence_adjustment:
            # Tighter stop for high confidence, wider for low confidence
            confidence_factor = 1.5 - signal_confidence
            stop_percentage *= confidence_factor
        
        # Calculate stop loss price (for long positions)
        stop_loss_price = entry_price * (1.0 - stop_percentage)
        
        return stop_loss_price
    
    def calculate_take_profit(
        self, 
        entry_price: float, 
        stop_loss_price: float, 
        signal_confidence: float
    ) -> float:
        """
        Calculate take profit price
        
        Args:
            entry_price: Entry price
            stop_loss_price: Stop loss price
            signal_confidence: Signal confidence (0.0-1.0)
            
        Returns:
            Take profit price
        """
        if not self.config.take_profit.enable_take_profit:
            return float('inf')
        
        take_profit_percentage = 0.0
        
        # Fixed percentage take profit
        if self.config.take_profit.fixed_percentage is not None:
            take_profit_percentage = self.config.take_profit.fixed_percentage
        
        # Risk-reward based take profit
        elif self.config.take_profit.risk_reward_ratio is not None and stop_loss_price > 0:
            risk_percentage = (entry_price - stop_loss_price) / entry_price
            take_profit_percentage = risk_percentage * self.config.take_profit.risk_reward_ratio
        
        # Default take profit (6%)
        else:
            take_profit_percentage = 0.06
        
        # Adjust based on confidence if enabled
        if self.config.take_profit.confidence_adjustment:
            # Higher target for high confidence
            confidence_factor = 0.5 + signal_confidence
            take_profit_percentage *= confidence_factor
        
        # Calculate take profit price (for long positions)
        take_profit_price = entry_price * (1.0 + take_profit_percentage)
        
        return take_profit_price
    
    def check_circuit_breaker(self) -> Tuple[bool, str]:
        """
        Check if circuit breaker should be triggered
        
        Returns:
            Tuple of (triggered, reason)
        """
        if not self.config.circuit_breaker.enable_circuit_breaker:
            return False, ""
        
        # Check daily loss limit
        if self.daily_pnl <= -self.config.circuit_breaker.daily_loss_limit:
            return True, f"Daily loss limit exceeded: {self.daily_pnl:.2%}"
        
        # Check weekly loss limit
        if self.weekly_pnl <= -self.config.circuit_breaker.weekly_loss_limit:
            return True, f"Weekly loss limit exceeded: {self.weekly_pnl:.2%}"
        
        # Check monthly loss limit
        if self.monthly_pnl <= -self.config.circuit_breaker.monthly_loss_limit:
            return True, f"Monthly loss limit exceeded: {self.monthly_pnl:.2%}"
        
        # Check consecutive losses
        if self.consecutive_losses >= self.config.circuit_breaker.consecutive_loss_limit:
            return True, f"Consecutive loss limit exceeded: {self.consecutive_losses} losses"
        
        return False, ""
    
    def evaluate_trading_signal(
        self, 
        signal: Dict[str, Any], 
        market_data: Dict[str, Any], 
        account_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluate trading signal and apply risk management
        
        Args:
            signal: Trading signal
            market_data: Market data
            account_info: Account information
            
        Returns:
            Enhanced signal with risk management
        """
        # Extract signal data
        symbol = signal.get("symbol", "")
        confidence = signal.get("confidence", 0.5)
        signal_type = signal.get("signal_type", "")
        sector = market_data.get("sector", "Unknown")
        
        # Extract market data
        current_price = market_data.get("price", 0.0)
        volatility = market_data.get("volatility", 0.02)  # Default 2%
        atr = market_data.get("atr", None)
        
        # Extract account data
        account_value = account_info.get("equity", 10000.0)
        
        # Check circuit breaker
        circuit_breaker_triggered, circuit_breaker_reason = self.check_circuit_breaker()
        
        # Calculate position size
        position_size = 0.0
        if not circuit_breaker_triggered:
            position_size = self.calculate_position_size(
                signal_confidence=confidence,
                volatility=volatility,
                sector=sector,
                symbol=symbol,
                account_value=account_value
            )
        
        # Calculate stop loss and take profit (for long positions)
        stop_loss = self.calculate_stop_loss(
            entry_price=current_price,
            signal_confidence=confidence,
            atr=atr
        )
        
        take_profit = self.calculate_take_profit(
            entry_price=current_price,
            stop_loss_price=stop_loss,
            signal_confidence=confidence
        )
        
        # For short positions, invert stop loss and take profit
        if signal_type.upper() == "SELL":
            stop_loss, take_profit = (
                current_price * (1.0 + (current_price - stop_loss) / current_price),
                current_price * (1.0 - (take_profit - current_price) / current_price)
            )
        
        # Create enhanced signal
        enhanced_signal = signal.copy()
        enhanced_signal.update({
            "position_size": position_size,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "risk_reward_ratio": (take_profit - current_price) / (current_price - stop_loss) if stop_loss > 0 and take_profit > current_price else 0.0,
            "circuit_breaker": {
                "triggered": circuit_breaker_triggered,
                "reason": circuit_breaker_reason
            },
            "trade_allowed": position_size > 0 and not circuit_breaker_triggered,
            "risk_management_applied": True
        })
        
        return enhanced_signal
    
    def update_trade_history(self, trade_result: Dict[str, Any]) -> None:
        """
        Update trade history and risk metrics
        
        Args:
            trade_result: Trade result
        """
        self.trade_history.append(trade_result)
        
        # Update PnL
        pnl_percentage = trade_result.get("pnl_percentage", 0.0)
        self.daily_pnl += pnl_percentage
        self.weekly_pnl += pnl_percentage
        self.monthly_pnl += pnl_percentage
        
        # Update consecutive losses
        if pnl_percentage < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
        
        # Update sector and stock exposure
        symbol = trade_result.get("symbol", "")
        sector = trade_result.get("sector", "Unknown")
        position_size_percentage = trade_result.get("position_size_percentage", 0.0)
        
        self.sector_exposure[sector] = self.sector_exposure.get(sector, 0.0) + position_size_percentage
        self.stock_exposure[symbol] = self.stock_exposure.get(symbol, 0.0) + position_size_percentage
    
    def reset_daily_metrics(self) -> None:
        """Reset daily risk metrics"""
        self.daily_pnl = 0.0
    
    def reset_weekly_metrics(self) -> None:
        """Reset weekly risk metrics"""
        self.weekly_pnl = 0.0
    
    def reset_monthly_metrics(self) -> None:
        """Reset monthly risk metrics"""
        self.monthly_pnl = 0.0
    
    def get_risk_metrics(self) -> Dict[str, Any]:
        """
        Get current risk metrics
        
        Returns:
            Risk metrics
        """
        return {
            "daily_pnl": self.daily_pnl,
            "weekly_pnl": self.weekly_pnl,
            "monthly_pnl": self.monthly_pnl,
            "consecutive_losses": self.consecutive_losses,
            "sector_exposure": self.sector_exposure,
            "stock_exposure": self.stock_exposure,
            "circuit_breaker_status": self.check_circuit_breaker()
        }
    
    def adjust_risk_profile(self, risk_profile: str) -> None:
        """
        Adjust risk profile
        
        Args:
            risk_profile: Risk profile (conservative/moderate/aggressive)
        """
        self.config.risk_profile = risk_profile
        
        # Update position sizing
        if risk_profile == "conservative":
            self.config.position_sizing.max_position_size = 0.03
            self.config.position_sizing.max_sector_exposure = 0.15
            self.config.position_sizing.max_single_stock_exposure = 0.05
        elif risk_profile == "moderate":
            self.config.position_sizing.max_position_size = 0.05
            self.config.position_sizing.max_sector_exposure = 0.20
            self.config.position_sizing.max_single_stock_exposure = 0.10
        elif risk_profile == "aggressive":
            self.config.position_sizing.max_position_size = 0.08
            self.config.position_sizing.max_sector_exposure = 0.30
            self.config.position_sizing.max_single_stock_exposure = 0.15
        
        # Update stop loss
        if risk_profile == "conservative":
            self.config.stop_loss.atr_multiplier = 1.5
        elif risk_profile == "moderate":
            self.config.stop_loss.atr_multiplier = 2.0
        elif risk_profile == "aggressive":
            self.config.stop_loss.atr_multiplier = 3.0
        
        # Update circuit breaker
        if risk_profile == "conservative":
            self.config.circuit_breaker.daily_loss_limit = 0.02
            self.config.circuit_breaker.weekly_loss_limit = 0.05
            self.config.circuit_breaker.monthly_loss_limit = 0.10
        elif risk_profile == "moderate":
            self.config.circuit_breaker.daily_loss_limit = 0.03
            self.config.circuit_breaker.weekly_loss_limit = 0.07
            self.config.circuit_breaker.monthly_loss_limit = 0.15
        elif risk_profile == "aggressive":
            self.config.circuit_breaker.daily_loss_limit = 0.05
            self.config.circuit_breaker.weekly_loss_limit = 0.10
            self.config.circuit_breaker.monthly_loss_limit = 0.20
