"""
Schemas for anomaly detection
"""
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import date
from pydantic import BaseModel, Field

from app.db.models import TransactionTypeEnum


class AnomalyType(str, Enum):
    """Types of anomalies that can be detected"""
    VOLUME = "volume"  # Unusual trade volume
    TIMING = "timing"  # Unusual timing relative to events
    CLUSTER = "cluster"  # Unusual clusters of related trades
    PATTERN = "pattern"  # Unusual trading patterns


class AnomalySeverity(str, Enum):
    """Severity levels for anomalies"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnomalyScore(BaseModel):
    """Score and details for an anomaly"""
    score: float = Field(..., description="Numerical score of the anomaly (higher is more anomalous)")
    severity: AnomalySeverity = Field(..., description="Severity level of the anomaly")
    description: str = Field(..., description="Human-readable description of why this is anomalous")


class TradeAnomaly(BaseModel):
    """Representation of an anomalous insider trade"""
    trade_id: int = Field(..., description="ID of the trade")
    company_name: str = Field(..., description="Name of the company")
    insider_name: str = Field(..., description="Name of the insider")
    transaction_date: date = Field(..., description="Date of the transaction")
    transaction_type: TransactionTypeEnum = Field(..., description="Type of transaction")
    shares_traded: int = Field(..., description="Number of shares traded")
    price_per_share: float = Field(..., description="Price per share")
    total_value: float = Field(..., description="Total value of the trade")
    anomaly_type: AnomalyType = Field(..., description="Type of anomaly detected")
    anomaly_score: AnomalyScore = Field(..., description="Score and details of the anomaly")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional details about the anomaly")


class AnomalyDetectionResult(BaseModel):
    """Result of anomaly detection across multiple methods"""
    anomalies: List[TradeAnomaly] = Field(..., description="List of all detected anomalies")
    anomalies_by_type: Dict[AnomalyType, List[TradeAnomaly]] = Field(
        ..., description="Anomalies grouped by type"
    )
    total_anomalies_found: int = Field(..., description="Total number of anomalies found")
    anomalies_returned: int = Field(..., description="Number of anomalies returned (after limiting)")


class VolumeAnomalyParams(BaseModel):
    """Parameters for volume-based anomaly detection"""
    lookback_days: int = Field(90, description="Number of days to look back for historical comparison")
    z_score_threshold: float = Field(2.5, description="Z-score threshold for anomaly detection")
    min_trade_value: float = Field(100000.0, description="Minimum trade value to consider")
    min_company_trades: int = Field(5, description="Minimum number of trades per company to establish baseline")


class TimingAnomalyParams(BaseModel):
    """Parameters for timing-based anomaly detection"""
    pre_announcement_days: int = Field(14, description="Days before announcement to consider suspicious")
    unusual_timing_threshold: float = Field(0.8, description="Threshold for unusual timing probability")
    min_trade_value: float = Field(100000.0, description="Minimum trade value to consider")


class ClusteringParams(BaseModel):
    """Parameters for cluster-based anomaly detection"""
    time_window_days: int = Field(5, description="Time window for grouping related trades")
    min_cluster_size: int = Field(3, description="Minimum size of a cluster to be considered anomalous")
    min_trade_value: float = Field(100000.0, description="Minimum trade value to consider")
    sector_focus: bool = Field(True, description="Whether to focus on trades within the same sector")


class AnomalyDetectionParams(BaseModel):
    """Combined parameters for all anomaly detection methods"""
    volume_params: Optional[VolumeAnomalyParams] = None
    timing_params: Optional[TimingAnomalyParams] = None
    clustering_params: Optional[ClusteringParams] = None
    include_volume: bool = Field(True, description="Whether to include volume-based anomalies")
    include_timing: bool = Field(True, description="Whether to include timing-based anomalies")
    include_clusters: bool = Field(True, description="Whether to include cluster-based anomalies")
    min_severity: AnomalySeverity = Field(AnomalySeverity.MEDIUM, description="Minimum severity to include")
    limit: int = Field(50, description="Maximum number of anomalies to return")
