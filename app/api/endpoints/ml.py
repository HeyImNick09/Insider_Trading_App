"""
API endpoints for machine learning models and predictions.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.ml import (
    ModelInfo, ModelMetrics, FeatureImportance, PredictionRequest, 
    PredictionResult, TrainingRequest, TrainingResult, TimeFrame,
    PredictionTarget, ModelType
)
from app.ml.model_training import train_and_save_model
from app.ml.model_evaluation import evaluate_model, generate_evaluation_plots
from app.ml.prediction_service import (
    make_prediction, batch_predict, get_active_models, get_best_model
)
from app.ml.visualization import (
    create_feature_importance_chart, create_prediction_dashboard,
    create_model_performance_dashboard
)
from app.core.logging import logger

router = APIRouter()


@router.post("/models/train", response_model=TrainingResult)
async def train_model(
    request: TrainingRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Train a new machine learning model
    """
    try:
        result = await train_and_save_model(db, request)
        return result
    except Exception as e:
        logger.error(f"Model training failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Model training failed: {str(e)}")


@router.get("/models", response_model=List[ModelInfo])
async def list_models(
    timeframe: Optional[TimeFrame] = None,
    prediction_target: Optional[PredictionTarget] = None,
    active_only: bool = True
):
    """
    List available models
    """
    try:
        models = await get_active_models(timeframe, prediction_target)
        return models
    except Exception as e:
        logger.error(f"Failed to list models: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")


@router.get("/models/{model_id}", response_model=ModelInfo)
async def get_model(model_id: str):
    """
    Get model information
    """
    try:
        from app.ml.model_training import load_model
        _, model_info = load_model(model_id)
        return model_info
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    except Exception as e:
        logger.error(f"Failed to get model {model_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get model: {str(e)}")


@router.get("/models/{model_id}/evaluate", response_model=Dict[str, Any])
async def evaluate_model_endpoint(
    model_id: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    cv_folds: int = Query(5, ge=2, le=10),
    db: AsyncSession = Depends(get_db)
):
    """
    Evaluate model performance
    """
    try:
        evaluation_results = await evaluate_model(
            db=db,
            model_id=model_id,
            start_date=start_date,
            end_date=end_date,
            cv_folds=cv_folds,
            save_results=True
        )
        
        # Generate plots
        plot_files = generate_evaluation_plots(
            model_id=model_id,
            evaluation_results=evaluation_results,
            save_plots=True
        )
        
        # Add plot file paths to results
        evaluation_results["plot_files"] = plot_files
        
        return evaluation_results
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    except Exception as e:
        logger.error(f"Model evaluation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Model evaluation failed: {str(e)}")


@router.post("/predict", response_model=PredictionResult)
async def predict(
    request: PredictionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Make a prediction using a trained model
    """
    try:
        result = await make_prediction(db, request)
        
        if not result:
            raise HTTPException(status_code=500, detail="Prediction failed")
            
        return result
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.post("/predict/batch", response_model=List[Optional[PredictionResult]])
async def batch_predictions(
    requests: List[PredictionRequest],
    db: AsyncSession = Depends(get_db)
):
    """
    Make batch predictions
    """
    try:
        results = await batch_predict(db, requests)
        return results
    except Exception as e:
        logger.error(f"Batch prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")


@router.get("/models/{model_id}/feature-importance", response_model=Dict[str, Any])
async def get_feature_importance_chart(
    model_id: str,
    top_n: int = Query(15, ge=5, le=50)
):
    """
    Get feature importance chart for a model
    """
    try:
        from app.ml.model_training import load_model
        _, model_info = load_model(model_id)
        
        if not model_info.feature_importances:
            raise HTTPException(status_code=404, detail="No feature importances available for this model")
            
        chart = create_feature_importance_chart(
            feature_importances=model_info.feature_importances,
            top_n=top_n,
            title=f"Feature Importance - {model_info.name}"
        )
        
        return chart
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    except Exception as e:
        logger.error(f"Failed to get feature importance chart: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get feature importance chart: {str(e)}")


@router.get("/models/{model_id}/dashboard", response_model=Dict[str, Any])
async def get_model_dashboard(
    model_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance dashboard for a model
    """
    try:
        from app.ml.model_training import load_model
        _, model_info = load_model(model_id)
        
        # Get latest evaluation results
        evaluation_results = await evaluate_model(
            db=db,
            model_id=model_id,
            save_results=False
        )
        
        # Create dashboard
        dashboard = create_model_performance_dashboard(
            model_info=model_info,
            evaluation_results=evaluation_results
        )
        
        return dashboard
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    except Exception as e:
        logger.error(f"Failed to get model dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get model dashboard: {str(e)}")


@router.post("/predict/dashboard", response_model=Dict[str, Any])
async def get_prediction_dashboard(
    request: PredictionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Get prediction dashboard
    """
    try:
        # Make prediction
        result = await make_prediction(db, request)
        
        if not result:
            raise HTTPException(status_code=500, detail="Prediction failed")
        
        # Get model info
        from app.ml.model_training import load_model
        _, model_info = load_model(result.model_id)
        
        # Create dashboard
        dashboard = create_prediction_dashboard(
            prediction_result=result,
            feature_importances=model_info.feature_importances
        )
        
        # Add prediction result
        dashboard["prediction"] = result.dict()
        
        return dashboard
    except Exception as e:
        logger.error(f"Failed to get prediction dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get prediction dashboard: {str(e)}")
