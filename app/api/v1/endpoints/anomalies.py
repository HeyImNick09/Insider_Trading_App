"""
API endpoints for anomaly detection
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.schemas.anomalies import (
    AnomalyDetectionResult,
    AnomalyDetectionParams,
    AnomalySeverity,
    AnomalyType,
    VolumeAnomalyParams,
    TimingAnomalyParams,
    ClusteringParams
)
from app.schemas.user import User
from app.services.anomaly_detection import (
    get_anomalies,
    detect_volume_anomalies,
    detect_timing_anomalies,
    detect_cluster_anomalies
)

router = APIRouter()


@router.get("/", response_model=AnomalyDetectionResult)
async def get_all_anomalies(
    include_volume: bool = Query(True, description="Include volume-based anomalies"),
    include_timing: bool = Query(True, description="Include timing-based anomalies"),
    include_clusters: bool = Query(True, description="Include cluster-based anomalies"),
    min_severity: AnomalySeverity = Query(AnomalySeverity.MEDIUM, description="Minimum severity level"),
    limit: int = Query(50, description="Maximum number of anomalies to return"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all detected anomalies across different detection methods
    """
    result = await get_anomalies(
        db=db,
        include_volume=include_volume,
        include_timing=include_timing,
        include_clusters=include_clusters,
        min_severity=min_severity,
        limit=limit
    )
    return result


@router.get("/volume", response_model=List[AnomalyDetectionResult])
async def get_volume_anomalies(
    lookback_days: int = Query(90, description="Days to look back for historical comparison"),
    z_score_threshold: float = Query(2.5, description="Z-score threshold for anomaly detection"),
    min_trade_value: float = Query(100000.0, description="Minimum trade value to consider"),
    min_company_trades: int = Query(5, description="Minimum trades per company for baseline"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get anomalies based on unusual trade volumes
    """
    params = VolumeAnomalyParams(
        lookback_days=lookback_days,
        z_score_threshold=z_score_threshold,
        min_trade_value=min_trade_value,
        min_company_trades=min_company_trades
    )
    
    anomalies = await detect_volume_anomalies(db=db, params=params)
    
    # Convert to AnomalyDetectionResult format for consistent API
    result = AnomalyDetectionResult(
        anomalies=anomalies,
        anomalies_by_type={AnomalyType.VOLUME: anomalies},
        total_anomalies_found=len(anomalies),
        anomalies_returned=len(anomalies)
    )
    
    return result


@router.get("/timing", response_model=List[AnomalyDetectionResult])
async def get_timing_anomalies(
    pre_announcement_days: int = Query(14, description="Days before announcement to consider"),
    unusual_timing_threshold: float = Query(0.8, description="Threshold for unusual timing"),
    min_trade_value: float = Query(100000.0, description="Minimum trade value to consider"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get anomalies based on unusual trade timing
    """
    params = TimingAnomalyParams(
        pre_announcement_days=pre_announcement_days,
        unusual_timing_threshold=unusual_timing_threshold,
        min_trade_value=min_trade_value
    )
    
    anomalies = await detect_timing_anomalies(db=db, params=params)
    
    # Convert to AnomalyDetectionResult format for consistent API
    result = AnomalyDetectionResult(
        anomalies=anomalies,
        anomalies_by_type={AnomalyType.TIMING: anomalies},
        total_anomalies_found=len(anomalies),
        anomalies_returned=len(anomalies)
    )
    
    return result


@router.get("/clusters", response_model=List[AnomalyDetectionResult])
async def get_cluster_anomalies(
    time_window_days: int = Query(5, description="Time window for grouping related trades"),
    min_cluster_size: int = Query(3, description="Minimum size of anomalous cluster"),
    min_trade_value: float = Query(100000.0, description="Minimum trade value to consider"),
    sector_focus: bool = Query(True, description="Focus on trades within same sector"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get anomalies based on clusters of related trades
    """
    params = ClusteringParams(
        time_window_days=time_window_days,
        min_cluster_size=min_cluster_size,
        min_trade_value=min_trade_value,
        sector_focus=sector_focus
    )
    
    anomalies = await detect_cluster_anomalies(db=db, params=params)
    
    # Convert to AnomalyDetectionResult format for consistent API
    result = AnomalyDetectionResult(
        anomalies=anomalies,
        anomalies_by_type={AnomalyType.CLUSTER: anomalies},
        total_anomalies_found=len(anomalies),
        anomalies_returned=len(anomalies)
    )
    
    return result


@router.post("/custom", response_model=AnomalyDetectionResult)
async def detect_custom_anomalies(
    params: AnomalyDetectionParams,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Detect anomalies with custom parameters
    """
    result = await get_anomalies(
        db=db,
        include_volume=params.include_volume,
        include_timing=params.include_timing,
        include_clusters=params.include_clusters,
        min_severity=params.min_severity,
        limit=params.limit
    )
    return result
