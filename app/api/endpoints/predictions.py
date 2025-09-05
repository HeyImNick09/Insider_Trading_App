"""
API endpoints for predictive analytics
"""
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.security import get_current_active_superuser, get_current_active_user
from app.db.session import get_db
from app.ml.predictive_analytics import predictive_analytics_service
from app.models.user import User
from app.schemas.predictions import (
    PredictionRequest,
    TopPredictionsRequest,
    TradePrediction,
    SectorPredictions,
    TrainModelResponse,
)

router = APIRouter()


@router.post("/train", response_model=TrainModelResponse)
async def train_predictive_models(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_superuser),
) -> Any:
    """
    Train predictive models for insider trading patterns.
    Requires superuser privileges.
    """
    success = await predictive_analytics_service.train_models(db)
    
    if success:
        return {
            "success": True,
            "message": "Models trained successfully",
            "last_training_date": predictive_analytics_service.last_training_date.isoformat() 
                if predictive_analytics_service.last_training_date else None
        }
    else:
        return {
            "success": False,
            "message": "Failed to train models. Check logs for details.",
            "last_training_date": None
        }


@router.post("/predict-trade", response_model=TradePrediction)
async def predict_price_movement(
    request: PredictionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Predict price movement based on an insider trade
    """
    if not predictive_analytics_service.classification_model:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Predictive models have not been trained yet. Please train models first."
        )
    
    prediction = await predictive_analytics_service.predict_price_movement(db, request.trade_id)
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not generate prediction for trade ID {request.trade_id}"
        )
    
    return prediction


@router.post("/top-predictions", response_model=List[TradePrediction])
async def get_top_predictions(
    request: TopPredictionsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get top predicted trades based on confidence
    """
    if not predictive_analytics_service.classification_model:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Predictive models have not been trained yet. Please train models first."
        )
    
    predictions = await predictive_analytics_service.get_top_predicted_trades(
        db, 
        limit=request.limit, 
        min_confidence=request.min_confidence,
        direction=request.direction
    )
    
    return predictions


@router.get("/sector-predictions", response_model=Dict[str, Any])
async def get_sector_predictions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get prediction summary by sector
    """
    if not predictive_analytics_service.classification_model:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Predictive models have not been trained yet. Please train models first."
        )
    
    sector_predictions = await predictive_analytics_service.get_sector_prediction_summary(db)
    
    return sector_predictions
