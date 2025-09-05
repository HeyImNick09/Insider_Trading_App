# Risk Management Integration Guide

This guide explains how to integrate the machine learning prediction system with professional-grade risk management features for the insider trading analysis application.

## Table of Contents

- [Overview](#overview)
- [Risk Management Framework](#risk-management-framework)
- [ML-Powered Risk Controls](#ml-powered-risk-controls)
- [Position Sizing](#position-sizing)
- [Stop-Loss Mechanisms](#stop-loss-mechanisms)
- [Adaptive Strategies](#adaptive-strategies)
- [Circuit Breakers](#circuit-breakers)
- [Implementation Examples](#implementation-examples)

## Overview

Effective risk management is critical for any trading system. This guide demonstrates how to leverage our machine learning models to implement professional-grade risk management features that minimize losses and optimize trading performance.

## Risk Management Framework

Our risk management framework consists of five key components:

1. **Risk Assessment**: ML-powered evaluation of trade risk
2. **Position Sizing**: Dynamic position sizing based on prediction confidence
3. **Stop-Loss Mechanisms**: Automated stop-loss placement using ML predictions
4. **Adaptive Strategies**: Strategy adjustment based on market conditions
5. **Circuit Breakers**: System-wide protection against excessive losses

## ML-Powered Risk Controls

### Risk Score Calculation

Use prediction confidence and feature importance to calculate a risk score for each trade:

```python
from app.ml.prediction_service import make_prediction
from app.schemas.ml import PredictionRequest
from sqlalchemy.ext.asyncio import AsyncSession

async def calculate_risk_score(db: AsyncSession, ticker: str, timeframe: str = "medium"):
    """Calculate risk score based on ML predictions"""
    
    # Make prediction
    request = PredictionRequest(ticker=ticker, timeframe=timeframe)
    prediction = await make_prediction(db, request)
    
    if not prediction:
        return None
    
    # Extract key metrics
    prediction_value = prediction.prediction_value  # e.g., 0.05 for 5% predicted change
    confidence = prediction.prediction_probability  # e.g., 0.85 for 85% confidence
    
    # Calculate volatility risk from feature contributions
    volatility_risk = 0
    feature_contributions = prediction.feature_contributions or {}
    volatility_features = ["company_price_volatility", "price_to_52w_high", "price_to_52w_low"]
    
    for feature in volatility_features:
        if feature in feature_contributions:
            volatility_risk += abs(feature_contributions[feature])
    
    # Calculate overall risk score (0-100, higher means more risky)
    # Low confidence = higher risk
    # High volatility = higher risk
    # Extreme predictions (very positive or very negative) = higher risk
    risk_score = (
        (1 - confidence) * 40 +  # Confidence component (0-40)
        volatility_risk * 30 +   # Volatility component (0-30)
        abs(prediction_value) * 30  # Prediction extremity component (0-30)
    )
    
    return min(max(risk_score, 0), 100)  # Clamp between 0-100
```

### Risk Categories

Define risk categories based on the calculated risk score:

```python
def get_risk_category(risk_score: float):
    """Get risk category from risk score"""
    if risk_score < 20:
        return "Very Low"
    elif risk_score < 40:
        return "Low"
    elif risk_score < 60:
        return "Medium"
    elif risk_score < 80:
        return "High"
    else:
        return "Very High"
```

## Position Sizing

Implement dynamic position sizing based on risk score and prediction confidence:

```python
def calculate_position_size(account_value: float, risk_score: float, max_position_pct: float = 0.05):
    """Calculate position size based on risk score
    
    Args:
        account_value: Total account value
        risk_score: Risk score (0-100)
        max_position_pct: Maximum position size as percentage of account (0.0-1.0)
    
    Returns:
        Position size in account value currency
    """
    # Convert risk score to risk factor (higher risk = smaller position)
    # Risk factor ranges from 0.2 (very high risk) to 1.0 (very low risk)
    risk_factor = 1.0 - (risk_score / 100) * 0.8
    
    # Calculate position size
    position_size = account_value * max_position_pct * risk_factor
    
    return position_size
```

### Kelly Criterion Integration

For more sophisticated position sizing, integrate the Kelly Criterion with ML predictions:

```python
def kelly_position_size(account_value: float, win_probability: float, 
                        win_loss_ratio: float, max_position_pct: float = 0.05):
    """Calculate position size using Kelly Criterion
    
    Args:
        account_value: Total account value
        win_probability: Probability of winning (0.0-1.0)
        win_loss_ratio: Ratio of average win to average loss
        max_position_pct: Maximum position size as percentage of account (0.0-1.0)
    
    Returns:
        Position size in account value currency
    """
    # Calculate Kelly percentage
    kelly_pct = win_probability - ((1 - win_probability) / win_loss_ratio)
    
    # Apply half-Kelly for more conservative sizing
    half_kelly = kelly_pct * 0.5
    
    # Limit to maximum position size
    position_pct = min(half_kelly, max_position_pct)
    
    # Ensure position size is not negative
    position_pct = max(position_pct, 0)
    
    return account_value * position_pct
```

## Stop-Loss Mechanisms

Implement ML-powered stop-loss placement:

```python
async def calculate_stop_loss(db: AsyncSession, ticker: str, entry_price: float, 
                             timeframe: str = "short", risk_tolerance: float = 0.02):
    """Calculate optimal stop-loss level using ML predictions
    
    Args:
        db: Database session
        ticker: Stock ticker symbol
        entry_price: Entry price for the position
        timeframe: Prediction timeframe
        risk_tolerance: Maximum acceptable loss (0.0-1.0)
    
    Returns:
        Recommended stop-loss price
    """
    # Get volatility prediction
    request = PredictionRequest(
        ticker=ticker,
        timeframe=timeframe,
        prediction_target="volatility"
    )
    
    volatility_prediction = await make_prediction(db, request)
    
    if not volatility_prediction:
        # Fallback to default risk tolerance if prediction fails
        return entry_price * (1 - risk_tolerance)
    
    # Use predicted volatility to set stop-loss
    # Higher volatility = wider stop-loss to avoid premature exits
    volatility = volatility_prediction.prediction_value
    
    # Scale risk tolerance based on volatility
    # For high volatility stocks, we need wider stops to avoid noise
    adjusted_risk = risk_tolerance * (1 + volatility * 2)
    
    # Cap maximum risk
    adjusted_risk = min(adjusted_risk, risk_tolerance * 3)
    
    # Calculate stop-loss price
    stop_loss_price = entry_price * (1 - adjusted_risk)
    
    return stop_loss_price
```

### Trailing Stop-Loss

Implement adaptive trailing stops based on ML predictions:

```python
async def calculate_trailing_stop(db: AsyncSession, ticker: str, entry_price: float,
                                 current_price: float, timeframe: str = "short"):
    """Calculate adaptive trailing stop level
    
    Args:
        db: Database session
        ticker: Stock ticker symbol
        entry_price: Entry price for the position
        current_price: Current market price
        timeframe: Prediction timeframe
    
    Returns:
        Recommended trailing stop price
    """
    # Calculate profit so far
    profit_pct = (current_price - entry_price) / entry_price
    
    # Get volatility prediction
    request = PredictionRequest(
        ticker=ticker,
        timeframe=timeframe,
        prediction_target="volatility"
    )
    
    volatility_prediction = await make_prediction(db, request)
    volatility = volatility_prediction.prediction_value if volatility_prediction else 0.02
    
    # Calculate trailing percentage based on volatility and profit
    # Higher profit = tighter trail to lock in gains
    # Higher volatility = wider trail to avoid premature exits
    if profit_pct < 0.05:
        # Small profit, wider trail
        trail_pct = 0.5 * volatility
    elif profit_pct < 0.10:
        # Medium profit, medium trail
        trail_pct = 0.4 * volatility
    else:
        # Large profit, tighter trail
        trail_pct = 0.3 * volatility
    
    # Ensure minimum trail
    trail_pct = max(trail_pct, 0.005)  # Minimum 0.5% trail
    
    # Calculate trailing stop price
    trailing_stop = current_price * (1 - trail_pct)
    
    # Ensure trailing stop is above entry for profitable trades
    if profit_pct > 0.03:  # If we have more than 3% profit
        trailing_stop = max(trailing_stop, entry_price * 1.005)  # Ensure at least 0.5% profit
    
    return trailing_stop
```

## Adaptive Strategies

Implement strategy adjustment based on market conditions and ML predictions:

```python
async def select_trading_strategy(db: AsyncSession, market_conditions: dict):
    """Select appropriate trading strategy based on market conditions and ML predictions
    
    Args:
        db: Database session
        market_conditions: Dictionary of market condition indicators
    
    Returns:
        Selected strategy name and parameters
    """
    # Get market trend prediction
    market_index = market_conditions.get("market_index", "SPY")
    
    request = PredictionRequest(
        ticker=market_index,
        timeframe="medium",
        prediction_target="price_direction"
    )
    
    market_prediction = await make_prediction(db, request)
    
    if not market_prediction:
        # Default to neutral strategy if prediction fails
        return {
            "strategy": "neutral",
            "parameters": {"max_position_size": 0.03, "risk_tolerance": 0.02}
        }
    
    # Get market volatility
    market_volatility = market_conditions.get("volatility", "medium")
    
    # Select strategy based on predictions and conditions
    if market_prediction.prediction_value > 0.1:  # Strong bullish prediction
        if market_volatility == "high":
            return {
                "strategy": "momentum_conservative",
                "parameters": {"max_position_size": 0.04, "risk_tolerance": 0.025}
            }
        else:
            return {
                "strategy": "momentum_aggressive",
                "parameters": {"max_position_size": 0.05, "risk_tolerance": 0.03}
            }
    elif market_prediction.prediction_value > 0:  # Mild bullish prediction
        return {
            "strategy": "selective_bullish",
            "parameters": {"max_position_size": 0.03, "risk_tolerance": 0.02}
        }
    elif market_prediction.prediction_value > -0.1:  # Mild bearish prediction
        return {
            "strategy": "defensive",
            "parameters": {"max_position_size": 0.02, "risk_tolerance": 0.015}
        }
    else:  # Strong bearish prediction
        return {
            "strategy": "capital_preservation",
            "parameters": {"max_position_size": 0.01, "risk_tolerance": 0.01}
        }
```

## Circuit Breakers

Implement system-wide protection mechanisms:

```python
class RiskManager:
    def __init__(self):
        self.daily_loss_limit = 0.03  # 3% max daily portfolio loss
        self.weekly_loss_limit = 0.07  # 7% max weekly portfolio loss
        self.drawdown_limit = 0.15  # 15% max drawdown from peak
        self.consecutive_loss_limit = 5  # Max consecutive losing trades
        
        # State tracking
        self.starting_value = 0
        self.peak_value = 0
        self.current_value = 0
        self.daily_loss = 0
        self.weekly_loss = 0
        self.consecutive_losses = 0
        self.trading_enabled = True
    
    def update_portfolio_value(self, new_value: float):
        """Update portfolio value and check circuit breakers"""
        if self.starting_value == 0:
            self.starting_value = new_value
            self.peak_value = new_value
        
        # Update peak value
        if new_value > self.peak_value:
            self.peak_value = new_value
        
        # Calculate losses
        previous_value = self.current_value or new_value
        daily_change = (new_value - previous_value) / previous_value
        
        if daily_change < 0:
            self.daily_loss += abs(daily_change)
            self.weekly_loss += abs(daily_change)
            
            if self.consecutive_losses >= 0:  # Not coming off a win
                self.consecutive_losses += 1
            else:
                self.consecutive_losses = 1
        else:
            self.consecutive_losses = 0
        
        # Update current value
        self.current_value = new_value
        
        # Check circuit breakers
        self.check_circuit_breakers()
    
    def check_circuit_breakers(self):
        """Check if any circuit breakers have been triggered"""
        # Calculate drawdown
        drawdown = (self.peak_value - self.current_value) / self.peak_value
        
        # Check limits
        if self.daily_loss >= self.daily_loss_limit:
            self.trading_enabled = False
            self.log_circuit_breaker("Daily loss limit exceeded")
        
        if self.weekly_loss >= self.weekly_loss_limit:
            self.trading_enabled = False
            self.log_circuit_breaker("Weekly loss limit exceeded")
        
        if drawdown >= self.drawdown_limit:
            self.trading_enabled = False
            self.log_circuit_breaker("Maximum drawdown exceeded")
        
        if self.consecutive_losses >= self.consecutive_loss_limit:
            self.trading_enabled = False
            self.log_circuit_breaker("Too many consecutive losses")
    
    def reset_daily_metrics(self):
        """Reset daily metrics (call at end of trading day)"""
        self.daily_loss = 0
    
    def reset_weekly_metrics(self):
        """Reset weekly metrics (call at end of trading week)"""
        self.weekly_loss = 0
    
    def log_circuit_breaker(self, reason: str):
        """Log circuit breaker activation"""
        print(f"CIRCUIT BREAKER ACTIVATED: {reason}")
        print(f"Trading disabled until manual reset")
        # In a real system, send alerts, notifications, etc.
    
    def is_trading_allowed(self):
        """Check if trading is currently allowed"""
        return self.trading_enabled
    
    def manual_reset(self):
        """Manually reset circuit breakers after review"""
        self.trading_enabled = True
        print("Circuit breakers manually reset. Trading enabled.")
```

## Implementation Examples

### Complete Trade Management Example

Here's a complete example integrating ML predictions with risk management:

```python
import asyncio
from app.ml.prediction_service import make_prediction
from app.schemas.ml import PredictionRequest
from sqlalchemy.ext.asyncio import AsyncSession

class TradingSystem:
    def __init__(self, db: AsyncSession, risk_manager: RiskManager):
        self.db = db
        self.risk_manager = risk_manager
        self.account_value = 100000.0  # Initial account value
    
    async def evaluate_trade(self, ticker: str):
        """Evaluate a potential trade using ML predictions and risk management"""
        # Check if trading is allowed
        if not self.risk_manager.is_trading_allowed():
            print(f"Trading disabled due to risk limits. Skipping evaluation for {ticker}")
            return None
        
        # Get price prediction
        price_request = PredictionRequest(
            ticker=ticker,
            timeframe="medium",
            prediction_target="price_change"
        )
        
        price_prediction = await make_prediction(self.db, price_request)
        
        if not price_prediction or price_prediction.prediction_probability < 0.6:
            print(f"Insufficient prediction confidence for {ticker}")
            return None
        
        # Calculate risk score
        risk_score = await calculate_risk_score(self.db, ticker)
        
        if risk_score > 70:
            print(f"Risk too high for {ticker}: {risk_score}")
            return None
        
        # Determine trade direction
        direction = "buy" if price_prediction.prediction_value > 0 else "sell"
        
        # Get current market price (simplified)
        current_price = await get_market_price(ticker)
        
        # Calculate position size
        position_size = calculate_position_size(
            account_value=self.account_value,
            risk_score=risk_score,
            max_position_pct=0.05
        )
        
        # Calculate stop loss
        stop_loss = await calculate_stop_loss(
            db=self.db,
            ticker=ticker,
            entry_price=current_price,
            timeframe="short",
            risk_tolerance=0.02
        )
        
        # Calculate take profit based on prediction
        take_profit = current_price * (1 + abs(price_prediction.prediction_value) * 1.5)
        
        # Create trade plan
        trade_plan = {
            "ticker": ticker,
            "direction": direction,
            "entry_price": current_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "position_size": position_size,
            "risk_score": risk_score,
            "prediction": price_prediction.prediction_value,
            "confidence": price_prediction.prediction_probability
        }
        
        return trade_plan
    
    async def execute_trade(self, trade_plan):
        """Execute a trade based on the trade plan"""
        # In a real system, this would connect to a broker API
        print(f"Executing {trade_plan['direction']} order for {trade_plan['ticker']}")
        print(f"Position size: ${trade_plan['position_size']:.2f}")
        print(f"Entry: ${trade_plan['entry_price']:.2f}")
        print(f"Stop loss: ${trade_plan['stop_loss']:.2f}")
        print(f"Take profit: ${trade_plan['take_profit']:.2f}")
        
        # Track the trade in your database
        trade_id = await record_trade(self.db, trade_plan)
        
        return trade_id
    
    async def monitor_trade(self, trade_id):
        """Monitor an active trade and adjust as needed"""
        while True:
            # Get trade details
            trade = await get_trade(self.db, trade_id)
            
            if not trade or trade['status'] != 'active':
                break
            
            # Get current price
            current_price = await get_market_price(trade['ticker'])
            
            # Check stop loss and take profit
            if (trade['direction'] == 'buy' and current_price <= trade['stop_loss']) or \
               (trade['direction'] == 'sell' and current_price >= trade['stop_loss']):
                # Stop loss hit
                await close_trade(self.db, trade_id, current_price, 'stop_loss')
                print(f"Stop loss triggered for {trade['ticker']}")
                break
            
            if (trade['direction'] == 'buy' and current_price >= trade['take_profit']) or \
               (trade['direction'] == 'sell' and current_price <= trade['take_profit']):
                # Take profit hit
                await close_trade(self.db, trade_id, current_price, 'take_profit')
                print(f"Take profit triggered for {trade['ticker']}")
                break
            
            # Update trailing stop if needed
            if (trade['direction'] == 'buy' and current_price > trade['entry_price']) or \
               (trade['direction'] == 'sell' and current_price < trade['entry_price']):
                # In profit, update trailing stop
                new_stop = await calculate_trailing_stop(
                    self.db, 
                    trade['ticker'],
                    trade['entry_price'],
                    current_price
                )
                
                # Only move stop in favorable direction
                if (trade['direction'] == 'buy' and new_stop > trade['stop_loss']) or \
                   (trade['direction'] == 'sell' and new_stop < trade['stop_loss']):
                    await update_stop_loss(self.db, trade_id, new_stop)
                    print(f"Updated trailing stop to ${new_stop:.2f} for {trade['ticker']}")
            
            # Wait before next check
            await asyncio.sleep(60)  # Check every minute
```

### Strategy Adaptation Example

```python
async def adapt_to_market_conditions(db: AsyncSession, risk_manager: RiskManager):
    """Adapt trading strategy based on market conditions"""
    # Run this function periodically, e.g., daily
    
    # Get market conditions
    market_conditions = await get_market_conditions(db)
    
    # Select strategy based on conditions
    strategy = await select_trading_strategy(db, market_conditions)
    
    print(f"Adapting to market conditions. Selected strategy: {strategy['strategy']}")
    
    # Update risk parameters
    risk_manager.daily_loss_limit = strategy['parameters'].get('daily_loss_limit', risk_manager.daily_loss_limit)
    risk_manager.max_position_pct = strategy['parameters'].get('max_position_size', 0.05)
    
    # Update trading universe based on strategy
    if strategy['strategy'] == 'capital_preservation':
        # Only consider low-risk stocks in defensive mode
        trading_universe = await get_low_risk_stocks(db)
    elif strategy['strategy'] == 'momentum_aggressive':
        # Focus on high-momentum stocks in aggressive mode
        trading_universe = await get_high_momentum_stocks(db)
    else:
        # Default universe
        trading_universe = await get_default_trading_universe(db)
    
    return trading_universe
```

### Learning System Integration

```python
async def update_model_from_trade_results(db: AsyncSession, completed_trades):
    """Update ML models based on trade results to improve future predictions"""
    # This function would be called periodically to retrain models with new data
    
    # Extract features and outcomes from completed trades
    features = []
    outcomes = []
    
    for trade in completed_trades:
        # Get trade features
        trade_features = await extract_trade_features(db, trade)
        
        # Calculate outcome (profit/loss)
        outcome = (trade['exit_price'] - trade['entry_price']) / trade['entry_price']
        if trade['direction'] == 'sell':
            outcome = -outcome
        
        features.append(trade_features)
        outcomes.append(outcome)
    
    # Create training request
    training_request = TrainingRequest(
        name=f"Model_Update_{datetime.now().strftime('%Y%m%d')}",
        description="Model update with recent trade results",
        model_type=ModelType.REGRESSION,
        prediction_target=PredictionTarget.PRICE_CHANGE,
        timeframe=Timeframe.MEDIUM,
        custom_features=features,
        custom_targets=outcomes
    )
    
    # Train updated model
    model_info = await train_model(db, training_request)
    
    print(f"Model updated with {len(completed_trades)} recent trades")
    print(f"New model ID: {model_info.id}")
    
    # Analyze prediction errors to improve future predictions
    await analyze_prediction_errors(db, completed_trades)
```

By integrating these risk management components with our machine learning system, we create a professional-grade trading system that can adapt to market conditions, manage risk effectively, and continuously improve its performance over time.
