/**
 * API Types
 * 
 * TypeScript interfaces for API response data structures
 */

// Common types
export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message?: string;
  errors?: Record<string, string[]>;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// Authentication types
export interface AuthToken {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserProfile {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  is_active: boolean;
  role: string;
  created_at: string;
  last_login?: string;
}

// Position types
export interface Position {
  id: string;
  symbol: string;
  quantity: number;
  entry_price: number;
  current_price: number;
  cost_basis: number;
  market_value: number;
  unrealized_pl: number;
  unrealized_pl_percent: number;
  realized_pl: number;
  realized_pl_percent: number;
  allocation_percent: number;
  risk_score: number;
  risk_factors: RiskFactors;
  sector: string;
  industry: string;
  created_at: string;
  updated_at: string;
}

export interface RiskFactors {
  volatility: number;
  beta: number;
  var_95: number;
  max_drawdown: number;
  concentration: number;
}

// Signal types
export enum SignalDirection {
  BUY = 'BUY',
  SELL = 'SELL',
  HOLD = 'HOLD'
}

export enum SignalStrength {
  STRONG = 'STRONG',
  MODERATE = 'MODERATE',
  WEAK = 'WEAK'
}

export interface Signal {
  id: string;
  symbol: string;
  company_name: string;
  direction: SignalDirection;
  confidence_score: number;
  strength: SignalStrength;
  price_target?: number;
  time_horizon: string;
  expiration?: string;
  source: string;
  sector: string;
  industry: string;
  insider_sentiment?: number;
  created_at: string;
  updated_at: string;
}

// Filing types
export interface Filing {
  id: string;
  cik: string;
  company_name: string;
  ticker: string;
  form_type: string;
  filing_date: string;
  transaction_date: string;
  insider_name: string;
  insider_title: string;
  relationship: string;
  transaction_type: string;
  transaction_shares: number;
  transaction_price: number;
  transaction_value: number;
  shares_owned: number;
  sector: string;
  industry: string;
  url: string;
}

export interface InsiderRelationship {
  name: string;
  title: string;
  transactions_count: number;
  total_value: number;
  companies: string[];
}

// Market data types
export interface MarketData {
  symbol: string;
  price: number;
  change: number;
  change_percent: number;
  volume: number;
  avg_volume: number;
  high: number;
  low: number;
  open: number;
  prev_close: number;
  market_cap: number;
  pe_ratio?: number;
  dividend_yield?: number;
  technical_indicators: TechnicalIndicators;
  updated_at: string;
}

export interface TechnicalIndicators {
  sma_50: number;
  sma_200: number;
  ema_12: number;
  ema_26: number;
  rsi_14: number;
  macd: number;
  macd_signal: number;
  macd_histogram: number;
  bollinger_upper: number;
  bollinger_middle: number;
  bollinger_lower: number;
}

// Account types
export interface Account {
  id: string;
  name: string;
  type: string;
  broker: string;
  balance: number;
  buying_power: number;
  cash: number;
  equity: number;
  margin_used: number;
  margin_available: number;
  margin_utilization: number;
  day_trading_buying_power?: number;
  pattern_day_trader: boolean;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface AccountHistory {
  date: string;
  equity: number;
  cash: number;
  margin_used: number;
  deposits: number;
  withdrawals: number;
  realized_pl: number;
  unrealized_pl: number;
}

// Risk configuration types
export interface RiskConfig {
  id: string;
  max_position_size: number;
  max_position_size_percent: number;
  max_sector_exposure: number;
  max_sector_exposure_percent: number;
  stop_loss_percent: number;
  trailing_stop_percent: number;
  take_profit_percent: number;
  max_daily_loss: number;
  max_daily_loss_percent: number;
  circuit_breaker_threshold: number;
  risk_per_trade: number;
  risk_reward_ratio: number;
  position_sizing_method: string;
  created_at: string;
  updated_at: string;
}

// ML prediction types
export interface MLPrediction {
  id: string;
  symbol: string;
  model_name: string;
  model_version: string;
  prediction: number;
  confidence: number;
  confidence_interval_lower: number;
  confidence_interval_upper: number;
  features_used: string[];
  time_horizon: string;
  historical_accuracy: number;
  created_at: string;
  expires_at: string;
}

export interface ModelPerformance {
  model_name: string;
  model_version: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  mse: number;
  mae: number;
  training_date: string;
  sample_size: number;
}

// Performance analytics types
export interface PerformanceMetrics {
  total_return: number;
  total_return_percent: number;
  annualized_return: number;
  daily_return: number;
  daily_return_percent: number;
  weekly_return: number;
  weekly_return_percent: number;
  monthly_return: number;
  monthly_return_percent: number;
  ytd_return: number;
  ytd_return_percent: number;
  max_drawdown: number;
  max_drawdown_percent: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  volatility: number;
  alpha: number;
  beta: number;
  win_rate: number;
  profit_factor: number;
  average_win: number;
  average_loss: number;
}

export interface PerformanceHistory {
  date: string;
  equity: number;
  benchmark: number;
  daily_return: number;
  benchmark_daily_return: number;
  drawdown: number;
  benchmark_drawdown: number;
}

// Order types
export enum OrderStatus {
  NEW = 'NEW',
  PARTIALLY_FILLED = 'PARTIALLY_FILLED',
  FILLED = 'FILLED',
  CANCELED = 'CANCELED',
  REJECTED = 'REJECTED',
  EXPIRED = 'EXPIRED'
}

export enum OrderSide {
  BUY = 'BUY',
  SELL = 'SELL'
}

export enum OrderType {
  MARKET = 'MARKET',
  LIMIT = 'LIMIT',
  STOP = 'STOP',
  STOP_LIMIT = 'STOP_LIMIT',
  TRAILING_STOP = 'TRAILING_STOP'
}

export enum TimeInForce {
  DAY = 'DAY',
  GTC = 'GTC',
  IOC = 'IOC',
  FOK = 'FOK'
}

export interface Order {
  id: string;
  client_order_id?: string;
  symbol: string;
  side: OrderSide;
  type: OrderType;
  quantity: number;
  filled_quantity: number;
  price?: number;
  stop_price?: number;
  time_in_force: TimeInForce;
  status: OrderStatus;
  created_at: string;
  updated_at: string;
  filled_at?: string;
  expired_at?: string;
  canceled_at?: string;
  rejected_reason?: string;
  avg_fill_price?: number;
  commission?: number;
  execution_quality?: OrderExecutionQuality;
}

export interface OrderExecutionQuality {
  price_improvement: number;
  slippage: number;
  latency_ms: number;
  route: string;
  venue: string;
  effective_spread: number;
}

// Anomaly types
export enum AnomalySeverity {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  CRITICAL = 'CRITICAL'
}

export enum AnomalyType {
  PRICE_SPIKE = 'PRICE_SPIKE',
  VOLUME_SURGE = 'VOLUME_SURGE',
  VOLATILITY_INCREASE = 'VOLATILITY_INCREASE',
  CORRELATION_BREAK = 'CORRELATION_BREAK',
  INSIDER_ACTIVITY = 'INSIDER_ACTIVITY',
  NEWS_SENTIMENT = 'NEWS_SENTIMENT',
  TECHNICAL_PATTERN = 'TECHNICAL_PATTERN',
  MARKET_STRUCTURE = 'MARKET_STRUCTURE'
}

export interface Anomaly {
  id: string;
  symbol: string;
  type: AnomalyType;
  severity: AnomalySeverity;
  description: string;
  detected_at: string;
  expires_at: string;
  potential_impact: number;
  confidence: number;
  related_signals: string[];
  recommended_actions?: string[];
  metadata: Record<string, any>;
}
