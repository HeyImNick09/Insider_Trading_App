"""
Risk management service for trading based on insider trading predictions
"""
import logging
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Union
from decimal import Decimal

from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import InsiderTrade, Company, Order, Position, TradingAccount
from app.models.broker import OrderStatus, OrderType, OrderSide, TimeInForce
from app.core.config import settings
from app.services.cache import CacheService

logger = logging.getLogger(__name__)


class RiskManagementService:
    """
    Service for managing risk in trading operations based on insider trading predictions
    """
    def __init__(self, cache_service: CacheService = None):
        """
        Initialize the risk management service
        
        Args:
            cache_service: Optional cache service for caching risk calculations
        """
        self.cache_service = cache_service
        self.default_max_position_size = Decimal('0.05')  # 5% of portfolio by default
        self.default_stop_loss_pct = Decimal('0.03')      # 3% stop loss by default
        self.default_take_profit_pct = Decimal('0.05')    # 5% take profit by default
        self.default_max_sector_exposure = Decimal('0.20')  # 20% max exposure to a single sector
        self.default_max_trade_value = Decimal('10000')   # $10,000 max trade value
        self.default_confidence_threshold = 0.70          # 70% confidence threshold
        self.default_circuit_breaker_loss = Decimal('0.05')  # 5% daily loss triggers circuit breaker
        
    async def calculate_position_size(
        self,
        db: AsyncSession,
        account_id: int,
        ticker: str,
        prediction_confidence: float,
        prediction_change_pct: float,
        max_position_size: Optional[Decimal] = None
    ) -> Dict[str, Any]:
        """
        Calculate the appropriate position size based on account value, 
        prediction confidence, and risk parameters
        
        Args:
            db: Database session
            account_id: Trading account ID
            ticker: Stock ticker
            prediction_confidence: Confidence level of the prediction (0-1)
            prediction_change_pct: Predicted percentage change
            max_position_size: Maximum position size as percentage of portfolio (optional)
            
        Returns:
            Dictionary with position sizing information
        """
        # Get account information
        account_query = select(TradingAccount).where(TradingAccount.id == account_id)
        account_result = await db.execute(account_query)
        account = account_result.scalars().first()
        
        if not account:
            logger.warning(f"Account {account_id} not found")
            return {
                "success": False,
                "error": f"Account {account_id} not found",
                "position_size": 0,
                "max_shares": 0,
                "max_value": 0
            }
            
        # Get current positions to calculate sector exposure
        positions_query = select(Position).where(Position.account_id == account_id)
        positions_result = await db.execute(positions_query)
        positions = positions_result.scalars().all()
        
        # Get company information for the ticker
        company_query = select(Company).where(Company.ticker == ticker)
        company_result = await db.execute(company_query)
        company = company_result.scalars().first()
        
        if not company:
            logger.warning(f"Company with ticker {ticker} not found")
            return {
                "success": False,
                "error": f"Company with ticker {ticker} not found",
                "position_size": 0,
                "max_shares": 0,
                "max_value": 0
            }
            
        # Calculate current sector exposure
        sector = company.sector
        sector_exposure = Decimal('0')
        
        for position in positions:
            if hasattr(position, 'company') and position.company and position.company.sector == sector:
                sector_exposure += Decimal(str(position.market_value)) / Decimal(str(account.equity))
                
        # Determine max position size (smaller of default and provided)
        max_pos_size = max_position_size if max_position_size else self.default_max_position_size
        
        # Adjust position size based on prediction confidence and volatility
        confidence_factor = Decimal(str(prediction_confidence))
        
        # Get stock volatility (placeholder - would use actual volatility calculation)
        volatility = await self._get_stock_volatility(db, ticker)
        volatility_factor = Decimal('1') - (Decimal(str(volatility)) * Decimal('2'))
        volatility_factor = max(volatility_factor, Decimal('0.3'))  # Minimum 30% of normal size
        
        # Calculate sector constraint
        remaining_sector_capacity = self.default_max_sector_exposure - sector_exposure
        
        # Calculate base position size as percentage of portfolio
        base_position_size = max_pos_size * confidence_factor * volatility_factor
        
        # Apply sector constraint
        position_size = min(base_position_size, remaining_sector_capacity)
        
        # Calculate maximum dollar value
        max_value = Decimal(str(account.equity)) * position_size
        
        # Apply absolute maximum trade value
        max_value = min(max_value, self.default_max_trade_value)
        
        # Calculate maximum shares based on current price
        current_price = Decimal(str(company.last_price)) if hasattr(company, 'last_price') and company.last_price else Decimal('0')
        
        if current_price <= Decimal('0'):
            logger.warning(f"Invalid price for {ticker}: {current_price}")
            return {
                "success": False,
                "error": f"Invalid price for {ticker}: {current_price}",
                "position_size": 0,
                "max_shares": 0,
                "max_value": 0
            }
            
        max_shares = int(max_value / current_price) if current_price > 0 else 0
        
        return {
            "success": True,
            "account_id": account_id,
            "ticker": ticker,
            "position_size_pct": float(position_size),
            "max_shares": max_shares,
            "max_value": float(max_value),
            "current_price": float(current_price),
            "confidence": prediction_confidence,
            "sector": sector,
            "sector_exposure": float(sector_exposure),
            "volatility": volatility,
        }
        
    async def _get_stock_volatility(self, db: AsyncSession, ticker: str) -> float:
        """
        Get the volatility of a stock based on historical price data
        
        Args:
            db: Database session
            ticker: Stock ticker
            
        Returns:
            Volatility as a decimal (0-1 range)
        """
        # This would normally calculate actual volatility from price data
        # For now, we'll use a placeholder based on sector
        
        # Get company information for the ticker
        company_query = select(Company).where(Company.ticker == ticker)
        company_result = await db.execute(company_query)
        company = company_result.scalars().first()
        
        if not company:
            return 0.3  # Default moderate volatility
            
        # Assign volatility based on sector (simplified approach)
        sector_volatility = {
            "Technology": 0.4,
            "Healthcare": 0.35,
            "Financials": 0.25,
            "Consumer Discretionary": 0.3,
            "Industrials": 0.25,
            "Communication Services": 0.3,
            "Consumer Staples": 0.15,
            "Energy": 0.45,
            "Materials": 0.3,
            "Utilities": 0.15,
            "Real Estate": 0.25
        }
        
        return sector_volatility.get(company.sector, 0.3)
        
    async def calculate_stop_loss(
        self,
        entry_price: float,
        prediction_confidence: float,
        custom_stop_loss_pct: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Calculate stop loss price based on entry price and risk parameters
        
        Args:
            entry_price: Entry price for the position
            prediction_confidence: Confidence level of the prediction (0-1)
            custom_stop_loss_pct: Custom stop loss percentage (optional)
            
        Returns:
            Dictionary with stop loss information
        """
        # Determine stop loss percentage (tighter for lower confidence)
        stop_loss_pct = custom_stop_loss_pct if custom_stop_loss_pct is not None else float(self.default_stop_loss_pct)
        
        # Adjust stop loss based on confidence (tighter for lower confidence)
        confidence_adjusted_pct = stop_loss_pct * (1.5 - prediction_confidence)
        
        # Calculate stop loss price
        stop_loss_price = entry_price * (1 - confidence_adjusted_pct)
        
        return {
            "entry_price": entry_price,
            "stop_loss_price": stop_loss_price,
            "stop_loss_pct": confidence_adjusted_pct,
            "confidence": prediction_confidence
        }
        
    async def calculate_take_profit(
        self,
        entry_price: float,
        prediction_confidence: float,
        predicted_change_pct: float,
        custom_take_profit_pct: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Calculate take profit price based on entry price and prediction
        
        Args:
            entry_price: Entry price for the position
            prediction_confidence: Confidence level of the prediction (0-1)
            predicted_change_pct: Predicted percentage change
            custom_take_profit_pct: Custom take profit percentage (optional)
            
        Returns:
            Dictionary with take profit information
        """
        # Base take profit on predicted change if it's positive and significant
        if predicted_change_pct > 0 and prediction_confidence > 0.6:
            # Scale predicted change by confidence
            scaled_change = predicted_change_pct * prediction_confidence
            take_profit_pct = min(scaled_change / 100, float(self.default_take_profit_pct) * 2)
        else:
            # Use default or custom take profit
            take_profit_pct = custom_take_profit_pct if custom_take_profit_pct is not None else float(self.default_take_profit_pct)
            
        # Calculate take profit price
        take_profit_price = entry_price * (1 + take_profit_pct)
        
        return {
            "entry_price": entry_price,
            "take_profit_price": take_profit_price,
            "take_profit_pct": take_profit_pct,
            "confidence": prediction_confidence
        }
        
    async def check_circuit_breaker(
        self,
        db: AsyncSession,
        account_id: int,
        lookback_days: int = 1
    ) -> Dict[str, Any]:
        """
        Check if circuit breaker should be triggered based on recent losses
        
        Args:
            db: Database session
            account_id: Trading account ID
            lookback_days: Number of days to look back for losses
            
        Returns:
            Dictionary with circuit breaker status
        """
        # Get account information
        account_query = select(TradingAccount).where(TradingAccount.id == account_id)
        account_result = await db.execute(account_query)
        account = account_result.scalars().first()
        
        if not account:
            logger.warning(f"Account {account_id} not found")
            return {
                "circuit_breaker_triggered": False,
                "error": f"Account {account_id} not found"
            }
            
        # Get recent orders to calculate P&L
        lookback_date = datetime.utcnow() - timedelta(days=lookback_days)
        orders_query = (
            select(Order)
            .where(
                and_(
                    Order.account_id == account_id,
                    Order.created_at >= lookback_date,
                    Order.status == OrderStatus.FILLED
                )
            )
        )
        
        orders_result = await db.execute(orders_query)
        orders = orders_result.scalars().all()
        
        # Calculate realized P&L from orders
        realized_pnl = Decimal('0')
        
        for order in orders:
            if order.realized_pnl:
                realized_pnl += Decimal(str(order.realized_pnl))
                
        # Calculate unrealized P&L from current positions
        positions_query = select(Position).where(Position.account_id == account_id)
        positions_result = await db.execute(positions_query)
        positions = positions_result.scalars().all()
        
        unrealized_pnl = Decimal('0')
        
        for position in positions:
            if position.unrealized_pnl:
                unrealized_pnl += Decimal(str(position.unrealized_pnl))
                
        # Calculate total P&L
        total_pnl = realized_pnl + unrealized_pnl
        
        # Calculate P&L as percentage of account equity
        pnl_pct = total_pnl / Decimal(str(account.equity)) if account.equity else Decimal('0')
        
        # Check if circuit breaker should be triggered
        circuit_breaker_triggered = pnl_pct <= -self.default_circuit_breaker_loss
        
        return {
            "circuit_breaker_triggered": circuit_breaker_triggered,
            "account_id": account_id,
            "realized_pnl": float(realized_pnl),
            "unrealized_pnl": float(unrealized_pnl),
            "total_pnl": float(total_pnl),
            "pnl_pct": float(pnl_pct),
            "threshold": float(self.default_circuit_breaker_loss),
            "lookback_days": lookback_days
        }
        
    async def generate_trade_plan(
        self,
        db: AsyncSession,
        account_id: int,
        ticker: str,
        prediction: Dict[str, Any],
        custom_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive trade plan based on prediction and risk parameters
        
        Args:
            db: Database session
            account_id: Trading account ID
            ticker: Stock ticker
            prediction: Prediction dictionary from predictive analytics service
            custom_params: Custom risk parameters (optional)
            
        Returns:
            Dictionary with complete trade plan
        """
        # Extract prediction details
        prediction_direction = prediction.get('prediction', {}).get('direction')
        prediction_confidence = prediction.get('prediction', {}).get('confidence', 0)
        predicted_change_pct = prediction.get('prediction', {}).get('predicted_change_pct', 0)
        
        # Check confidence threshold
        confidence_threshold = custom_params.get('confidence_threshold') if custom_params else self.default_confidence_threshold
        
        if prediction_confidence < confidence_threshold:
            return {
                "success": False,
                "error": f"Prediction confidence {prediction_confidence} below threshold {confidence_threshold}",
                "recommendation": "Do not trade"
            }
            
        # Check circuit breaker
        circuit_breaker = await self.check_circuit_breaker(db, account_id)
        
        if circuit_breaker.get('circuit_breaker_triggered', False):
            return {
                "success": False,
                "error": "Circuit breaker triggered due to recent losses",
                "circuit_breaker": circuit_breaker,
                "recommendation": "Trading halted for risk management"
            }
            
        # Calculate position size
        position_sizing = await self.calculate_position_size(
            db,
            account_id,
            ticker,
            prediction_confidence,
            predicted_change_pct,
            max_position_size=custom_params.get('max_position_size') if custom_params else None
        )
        
        if not position_sizing.get('success', False):
            return {
                "success": False,
                "error": position_sizing.get('error', 'Position sizing failed'),
                "recommendation": "Unable to determine appropriate position size"
            }
            
        # Determine order side based on prediction direction
        order_side = OrderSide.BUY if prediction_direction == 'up' else OrderSide.SELL
        
        # Calculate entry price (use current price as estimate)
        entry_price = position_sizing.get('current_price', 0)
        
        if entry_price <= 0:
            return {
                "success": False,
                "error": f"Invalid entry price: {entry_price}",
                "recommendation": "Unable to determine entry price"
            }
            
        # Calculate stop loss
        stop_loss = await self.calculate_stop_loss(
            entry_price,
            prediction_confidence,
            custom_params.get('stop_loss_pct') if custom_params else None
        )
        
        # Calculate take profit
        take_profit = await self.calculate_take_profit(
            entry_price,
            prediction_confidence,
            predicted_change_pct,
            custom_params.get('take_profit_pct') if custom_params else None
        )
        
        # Calculate risk-reward ratio
        risk = entry_price - stop_loss['stop_loss_price'] if order_side == OrderSide.BUY else stop_loss['stop_loss_price'] - entry_price
        reward = take_profit['take_profit_price'] - entry_price if order_side == OrderSide.BUY else entry_price - take_profit['take_profit_price']
        risk_reward_ratio = reward / risk if risk > 0 else 0
        
        # Generate trade plan
        trade_plan = {
            "success": True,
            "account_id": account_id,
            "ticker": ticker,
            "prediction": {
                "direction": prediction_direction,
                "confidence": prediction_confidence,
                "predicted_change_pct": predicted_change_pct
            },
            "order": {
                "side": order_side.value,
                "quantity": position_sizing['max_shares'],
                "max_value": position_sizing['max_value'],
                "type": OrderType.LIMIT.value,
                "time_in_force": TimeInForce.DAY.value
            },
            "risk_management": {
                "entry_price": entry_price,
                "stop_loss_price": stop_loss['stop_loss_price'],
                "take_profit_price": take_profit['take_profit_price'],
                "stop_loss_pct": stop_loss['stop_loss_pct'],
                "take_profit_pct": take_profit['take_profit_pct'],
                "position_size_pct": position_sizing['position_size_pct'],
                "risk_reward_ratio": risk_reward_ratio
            },
            "recommendation": "Trade meets risk management criteria" if risk_reward_ratio >= 1.5 else "Trade has unfavorable risk-reward ratio"
        }
        
        return trade_plan
        
    async def adjust_for_market_conditions(
        self,
        db: AsyncSession,
        trade_plan: Dict[str, Any],
        market_condition: str
    ) -> Dict[str, Any]:
        """
        Adjust trade plan based on overall market conditions
        
        Args:
            db: Database session
            trade_plan: Original trade plan
            market_condition: Market condition ('bullish', 'bearish', or 'neutral')
            
        Returns:
            Adjusted trade plan
        """
        if not trade_plan.get('success', False):
            return trade_plan
            
        adjusted_plan = trade_plan.copy()
        
        # Extract original values
        order_side = trade_plan['order']['side']
        position_size_pct = trade_plan['risk_management']['position_size_pct']
        stop_loss_pct = trade_plan['risk_management']['stop_loss_pct']
        take_profit_pct = trade_plan['risk_management']['take_profit_pct']
        
        # Adjust based on market conditions
        if market_condition == 'bullish':
            # In bullish markets, be more aggressive with long positions, more conservative with shorts
            if order_side == OrderSide.BUY.value:
                # Increase position size and take profit, reduce stop loss for longs
                adjusted_position_size = position_size_pct * 1.2
                adjusted_stop_loss_pct = stop_loss_pct * 0.9
                adjusted_take_profit_pct = take_profit_pct * 1.2
            else:
                # Decrease position size, tighten stop loss and take profit for shorts
                adjusted_position_size = position_size_pct * 0.7
                adjusted_stop_loss_pct = stop_loss_pct * 0.8
                adjusted_take_profit_pct = take_profit_pct * 0.8
                
        elif market_condition == 'bearish':
            # In bearish markets, be more aggressive with short positions, more conservative with longs
            if order_side == OrderSide.SELL.value:
                # Increase position size and take profit, reduce stop loss for shorts
                adjusted_position_size = position_size_pct * 1.2
                adjusted_stop_loss_pct = stop_loss_pct * 0.9
                adjusted_take_profit_pct = take_profit_pct * 1.2
            else:
                # Decrease position size, tighten stop loss and take profit for longs
                adjusted_position_size = position_size_pct * 0.7
                adjusted_stop_loss_pct = stop_loss_pct * 0.8
                adjusted_take_profit_pct = take_profit_pct * 0.8
                
        else:  # neutral
            # In neutral markets, make minor adjustments
            adjusted_position_size = position_size_pct * 0.9  # Slightly reduce position size
            adjusted_stop_loss_pct = stop_loss_pct
            adjusted_take_profit_pct = take_profit_pct
            
        # Recalculate values
        entry_price = trade_plan['risk_management']['entry_price']
        
        if order_side == OrderSide.BUY.value:
            adjusted_stop_loss_price = entry_price * (1 - adjusted_stop_loss_pct)
            adjusted_take_profit_price = entry_price * (1 + adjusted_take_profit_pct)
        else:
            adjusted_stop_loss_price = entry_price * (1 + adjusted_stop_loss_pct)
            adjusted_take_profit_price = entry_price * (1 - adjusted_take_profit_pct)
            
        # Calculate new risk-reward ratio
        risk = entry_price - adjusted_stop_loss_price if order_side == OrderSide.BUY.value else adjusted_stop_loss_price - entry_price
        reward = adjusted_take_profit_price - entry_price if order_side == OrderSide.BUY.value else entry_price - adjusted_take_profit_price
        adjusted_risk_reward_ratio = reward / risk if risk > 0 else 0
        
        # Recalculate quantity based on adjusted position size
        account_id = trade_plan['account_id']
        account_query = select(TradingAccount).where(TradingAccount.id == account_id)
        account_result = await db.execute(account_query)
        account = account_result.scalars().first()
        
        if account:
            max_value = float(Decimal(str(account.equity)) * Decimal(str(adjusted_position_size)))
            adjusted_quantity = int(max_value / entry_price) if entry_price > 0 else 0
        else:
            adjusted_quantity = trade_plan['order']['quantity']
            max_value = trade_plan['order']['max_value']
            
        # Update adjusted plan
        adjusted_plan['order']['quantity'] = adjusted_quantity
        adjusted_plan['order']['max_value'] = max_value
        adjusted_plan['risk_management']['position_size_pct'] = adjusted_position_size
        adjusted_plan['risk_management']['stop_loss_price'] = adjusted_stop_loss_price
        adjusted_plan['risk_management']['take_profit_price'] = adjusted_take_profit_price
        adjusted_plan['risk_management']['stop_loss_pct'] = adjusted_stop_loss_pct
        adjusted_plan['risk_management']['take_profit_pct'] = adjusted_take_profit_pct
        adjusted_plan['risk_management']['risk_reward_ratio'] = adjusted_risk_reward_ratio
        adjusted_plan['market_condition'] = market_condition
        adjusted_plan['recommendation'] = "Trade meets risk management criteria" if adjusted_risk_reward_ratio >= 1.5 else "Trade has unfavorable risk-reward ratio"
        
        return adjusted_plan


# Create a singleton instance
risk_management_service = RiskManagementService()
