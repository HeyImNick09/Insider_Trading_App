"""
Prediction service for machine learning models.
Handles prediction requests and returns results.
"""
import os
import uuid
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional, Union
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.ml.model_training import load_model, MODEL_DIR
from app.ml.feature_engineering import extract_features_for_trade, get_company_features
from app.ml.model_evaluation import validate_prediction
from app.db.models import InsiderTrade, Company, StockPrice
from app.schemas.ml import (
    ModelType, PredictionTarget, TimeFrame, ModelInfo, 
    PredictionRequest, PredictionResult
)
from app.core.logging import logger
from app.core.config import settings


async def get_active_models(
    timeframe: Optional[TimeFrame] = None,
    prediction_target: Optional[PredictionTarget] = None
) -> List[ModelInfo]:
    """
    Get active models matching the criteria
    
    Args:
        timeframe: Filter by timeframe
        prediction_target: Filter by prediction target
        
    Returns:
        List of active model info
    """
    models = []
    
    # Check if models directory exists
    if not os.path.exists(MODEL_DIR):
        return models
    
    # List model directories
    model_dirs = [d for d in os.listdir(MODEL_DIR) if os.path.isdir(os.path.join(MODEL_DIR, d))]
    
    for model_id in model_dirs:
        # Check if info.json exists
        info_path = os.path.join(MODEL_DIR, model_id, "info.json")
        if not os.path.exists(info_path):
            continue
        
        # Load model info
        with open(info_path, "r") as f:
            model_info_dict = json.load(f)
            model_info = ModelInfo(**model_info_dict)
        
        # Filter by criteria
        if not model_info.is_active:
            continue
            
        if timeframe and model_info.timeframe != timeframe:
            continue
            
        if prediction_target and model_info.prediction_target != prediction_target:
            continue
        
        models.append(model_info)
    
    # Sort by created_at (newest first)
    models.sort(key=lambda x: x.created_at, reverse=True)
    
    return models


async def get_best_model(
    timeframe: TimeFrame,
    prediction_target: PredictionTarget
) -> Optional[str]:
    """
    Get the best model for a given timeframe and prediction target
    
    Args:
        timeframe: Timeframe for prediction
        prediction_target: Target of the prediction
        
    Returns:
        ID of the best model, or None if no models found
    """
    # Get active models matching criteria
    models = await get_active_models(timeframe, prediction_target)
    
    if not models:
        return None
    
    # For now, just return the most recently created model
    # In a real system, we would select based on performance metrics
    return models[0].id


async def prepare_features_for_prediction(
    db: AsyncSession,
    request: PredictionRequest
) -> Optional[Dict[str, Any]]:
    """
    Prepare features for prediction
    
    Args:
        db: Database session
        request: Prediction request
        
    Returns:
        Dictionary of features, or None if features cannot be prepared
    """
    features = {}
    
    # If trade_id is provided, extract features for that trade
    if request.trade_id:
        features = await extract_features_for_trade(
            db=db,
            trade_id=request.trade_id,
            lookback_days=90,
            forward_days=0  # No need for forward-looking data for prediction
        )
        
        if not features:
            logger.error(f"Failed to extract features for trade {request.trade_id}")
            return None
    
    # If company_id is provided, extract company features
    elif request.company_id:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=90)
        
        features = await get_company_features(
            db=db,
            company_id=request.company_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if not features:
            logger.error(f"Failed to extract features for company {request.company_id}")
            return None
    
    # If ticker is provided, find company and extract features
    elif request.ticker:
        # Find company by ticker
        from sqlalchemy import select
        from app.db.models import Company
        
        company_query = select(Company).where(Company.ticker == request.ticker)
        company_result = await db.execute(company_query)
        company = company_result.scalars().first()
        
        if not company:
            logger.error(f"Company with ticker {request.ticker} not found")
            return None
        
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=90)
        
        features = await get_company_features(
            db=db,
            company_id=company.id,
            start_date=start_date,
            end_date=end_date
        )
        
        if not features:
            logger.error(f"Failed to extract features for company {company.id} (ticker: {request.ticker})")
            return None
    
    # If custom features are provided, use those
    elif request.features:
        features = request.features
    
    else:
        logger.error("No valid source of features provided in request")
        return None
    
    return features


async def make_prediction(
    db: AsyncSession,
    request: PredictionRequest
) -> Optional[PredictionResult]:
    """
    Make a prediction using a trained model
    
    Args:
        db: Database session
        request: Prediction request
        
    Returns:
        Prediction result, or None if prediction fails
    """
    # Get model ID
    model_id = request.model_id
    
    # If no model ID is provided, find the best model
    if not model_id:
        model_id = await get_best_model(
            timeframe=request.timeframe,
            prediction_target=PredictionTarget.PRICE_CHANGE  # Default target
        )
        
        if not model_id:
            logger.error(f"No suitable model found for timeframe {request.timeframe}")
            return None
    
    # Load model
    try:
        pipeline, model_info = load_model(model_id)
    except Exception as e:
        logger.error(f"Failed to load model {model_id}: {str(e)}")
        return None
    
    # Prepare features
    features = await prepare_features_for_prediction(db, request)
    
    if not features:
        return None
    
    # Convert features to DataFrame
    features_df = pd.DataFrame([features])
    
    # Remove columns not needed for prediction
    for col in ['trade_id', 'transaction_date']:
        if col in features_df.columns:
            features_df = features_df.drop(columns=[col])
    
    # Make prediction
    try:
        prediction_value = pipeline.predict(features_df)[0]
        
        # Get prediction probability if available
        prediction_probability = None
        if hasattr(pipeline.named_steps['model'], 'predict_proba'):
            try:
                prediction_probability = float(pipeline.predict_proba(features_df)[0, 1])
            except:
                pass
        
        # Get feature contributions if available
        feature_contributions = None
        if hasattr(pipeline.named_steps['model'], 'feature_importances_'):
            try:
                importances = pipeline.named_steps['model'].feature_importances_
                feature_contributions = {
                    col: float(imp) for col, imp in zip(features_df.columns, importances)
                }
            except:
                pass
        
        # Validate prediction
        validation = validate_prediction(
            prediction_value=prediction_value,
            prediction_target=model_info.prediction_target,
            model_type=model_info.model_type
        )
        
        # Create prediction result
        result = PredictionResult(
            prediction_id=str(uuid.uuid4()),
            model_id=model_id,
            model_name=model_info.name,
            model_version=model_info.version,
            trade_id=request.trade_id,
            company_id=request.company_id,
            ticker=request.ticker,
            prediction_target=model_info.prediction_target,
            timeframe=model_info.timeframe,
            prediction_value=float(prediction_value),
            prediction_probability=prediction_probability,
            feature_contributions=feature_contributions,
            created_at=datetime.utcnow()
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        return None


async def batch_predict(
    db: AsyncSession,
    requests: List[PredictionRequest]
) -> List[Optional[PredictionResult]]:
    """
    Make batch predictions
    
    Args:
        db: Database session
        requests: List of prediction requests
        
    Returns:
        List of prediction results
    """
    results = []
    
    for request in requests:
        result = await make_prediction(db, request)
        results.append(result)
    
    return results
