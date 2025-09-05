"""
Anomaly detection service for identifying unusual insider trading patterns
"""
from typing import List, Dict, Any, Optional, Tuple
from datetime import date, datetime, timedelta
import numpy as np
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import InsiderTrade, Company, Insider, SectorEnum, TransactionTypeEnum
from app.schemas.anomalies import (
    AnomalyDetectionResult,
    TradeAnomaly,
    AnomalyType,
    AnomalyScore,
    AnomalySeverity,
    VolumeAnomalyParams,
    TimingAnomalyParams,
    ClusteringParams
)


async def detect_volume_anomalies(
    db: AsyncSession,
    params: Optional[VolumeAnomalyParams] = None
) -> List[TradeAnomaly]:
    """
    Detect anomalies based on unusual trade volumes
    
    Uses statistical methods to identify trades with volumes that are
    significantly different from historical patterns.
    """
    # Default parameters
    if params is None:
        params = VolumeAnomalyParams(
            lookback_days=90,
            z_score_threshold=2.5,
            min_trade_value=100000.0,
            min_company_trades=5
        )
    
    # Calculate the start date for historical comparison
    start_date = datetime.now().date() - timedelta(days=params.lookback_days)
    
    # First, get companies with sufficient trading history
    company_counts = select(
        InsiderTrade.company_id,
        func.count(InsiderTrade.id).label('trade_count'),
        func.avg(InsiderTrade.total_value).label('avg_value'),
        func.stddev(InsiderTrade.total_value).label('stddev_value')
    ).where(
        InsiderTrade.transaction_date >= start_date,
        InsiderTrade.total_value >= params.min_trade_value
    ).group_by(
        InsiderTrade.company_id
    ).having(
        func.count(InsiderTrade.id) >= params.min_company_trades
    )
    
    company_stats_result = await db.execute(company_counts)
    company_stats = {
        row.company_id: {
            'avg': row.avg_value,
            'stddev': row.stddev_value if row.stddev_value else row.avg_value * 0.1  # Fallback if stddev is None
        }
        for row in company_stats_result
    }
    
    if not company_stats:
        return []
    
    # Now get recent trades for these companies
    recent_date = datetime.now().date() - timedelta(days=30)
    company_ids = list(company_stats.keys())
    
    recent_trades_query = select(InsiderTrade).options(
        joinedload(InsiderTrade.company),
        joinedload(InsiderTrade.insider)
    ).where(
        InsiderTrade.company_id.in_(company_ids),
        InsiderTrade.transaction_date >= recent_date,
        InsiderTrade.total_value >= params.min_trade_value
    )
    
    recent_trades_result = await db.execute(recent_trades_query)
    recent_trades = recent_trades_result.scalars().all()
    
    # Calculate z-scores and identify anomalies
    anomalies = []
    for trade in recent_trades:
        company_id = trade.company_id
        if company_id not in company_stats:
            continue
            
        stats = company_stats[company_id]
        z_score = (trade.total_value - stats['avg']) / stats['stddev']
        
        if abs(z_score) >= params.z_score_threshold:
            severity = AnomalySeverity.HIGH if abs(z_score) >= params.z_score_threshold * 1.5 else AnomalySeverity.MEDIUM
            
            anomalies.append(
                TradeAnomaly(
                    trade_id=trade.id,
                    company_name=trade.company.name if trade.company else "Unknown",
                    insider_name=f"{trade.insider.first_name} {trade.insider.last_name}" if trade.insider else "Unknown",
                    transaction_date=trade.transaction_date,
                    transaction_type=trade.transaction_type,
                    shares_traded=trade.shares_traded,
                    price_per_share=trade.price_per_share,
                    total_value=trade.total_value,
                    anomaly_type=AnomalyType.VOLUME,
                    anomaly_score=AnomalyScore(
                        score=abs(z_score),
                        severity=severity,
                        description=f"Trade value is {abs(z_score):.2f} standard deviations from company average"
                    ),
                    details={
                        "z_score": z_score,
                        "company_avg_value": stats['avg'],
                        "company_stddev_value": stats['stddev']
                    }
                )
            )
    
    # Sort anomalies by score (highest first)
    anomalies.sort(key=lambda x: x.anomaly_score.score, reverse=True)
    return anomalies


async def detect_timing_anomalies(
    db: AsyncSession,
    params: Optional[TimingAnomalyParams] = None
) -> List[TradeAnomaly]:
    """
    Detect anomalies based on unusual trade timing patterns
    
    Identifies trades that occur at unusual times relative to company events
    or market conditions.
    """
    # Default parameters
    if params is None:
        params = TimingAnomalyParams(
            pre_announcement_days=14,
            unusual_timing_threshold=0.8,
            min_trade_value=100000.0
        )
    
    # This is a simplified implementation
    # In a real system, we would:
    # 1. Get company announcement dates (earnings, major news, etc.)
    # 2. Find trades that occurred shortly before these announcements
    # 3. Calculate probability scores based on historical patterns
    
    # For now, we'll return an empty list as this requires company event data
    return []


async def detect_cluster_anomalies(
    db: AsyncSession,
    params: Optional[ClusteringParams] = None
) -> List[TradeAnomaly]:
    """
    Detect anomalies based on clusters of related trades
    
    Identifies unusual patterns of multiple related trades across insiders
    or companies.
    """
    # Default parameters
    if params is None:
        params = ClusteringParams(
            time_window_days=5,
            min_cluster_size=3,
            min_trade_value=100000.0,
            sector_focus=True
        )
    
    # This is a simplified implementation
    # In a real system, we would:
    # 1. Group trades by time windows and related entities (companies in same sector, etc.)
    # 2. Apply clustering algorithms to identify unusual patterns
    # 3. Score clusters based on size, timing, and total value
    
    # For now, we'll return an empty list as this requires more complex analysis
    return []


async def get_anomalies(
    db: AsyncSession,
    include_volume: bool = True,
    include_timing: bool = True,
    include_clusters: bool = True,
    min_severity: AnomalySeverity = AnomalySeverity.MEDIUM,
    limit: int = 50
) -> AnomalyDetectionResult:
    """
    Get all detected anomalies across different detection methods
    """
    all_anomalies = []
    
    # Run enabled detection methods
    if include_volume:
        volume_anomalies = await detect_volume_anomalies(db)
        all_anomalies.extend(volume_anomalies)
    
    if include_timing:
        timing_anomalies = await detect_timing_anomalies(db)
        all_anomalies.extend(timing_anomalies)
    
    if include_clusters:
        cluster_anomalies = await detect_cluster_anomalies(db)
        all_anomalies.extend(cluster_anomalies)
    
    # Filter by severity
    filtered_anomalies = [
        a for a in all_anomalies 
        if a.anomaly_score.severity.value >= min_severity.value
    ]
    
    # Sort by score and limit results
    filtered_anomalies.sort(key=lambda x: x.anomaly_score.score, reverse=True)
    limited_anomalies = filtered_anomalies[:limit]
    
    # Group by type
    anomalies_by_type = {}
    for anomaly_type in AnomalyType:
        anomalies_by_type[anomaly_type] = [
            a for a in limited_anomalies if a.anomaly_type == anomaly_type
        ]
    
    return AnomalyDetectionResult(
        anomalies=limited_anomalies,
        anomalies_by_type=anomalies_by_type,
        total_anomalies_found=len(filtered_anomalies),
        anomalies_returned=len(limited_anomalies)
    )
