"""
Model evaluation and validation module.
Evaluates model performance and validates predictions.
"""
import os
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional, Union
from datetime import datetime, timedelta
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, mean_squared_error, mean_absolute_error, r2_score,
    confusion_matrix, classification_report
)
from sklearn.model_selection import cross_val_score, KFold, StratifiedKFold
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy.ext.asyncio import AsyncSession

from app.ml.model_training import load_model, MODEL_DIR
from app.ml.feature_engineering import create_feature_dataset
from app.schemas.ml import (
    ModelType, PredictionTarget, TimeFrame, ModelInfo, 
    ModelMetrics, FeatureImportance
)
from app.core.logging import logger


async def evaluate_model(
    db: AsyncSession,
    model_id: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    cv_folds: int = 5,
    save_results: bool = True
) -> Dict[str, Any]:
    """
    Evaluate a model's performance
    
    Args:
        db: Database session
        model_id: ID of the model to evaluate
        start_date: Start date for evaluation data
        end_date: End date for evaluation data
        cv_folds: Number of cross-validation folds
        save_results: Whether to save evaluation results
        
    Returns:
        Dictionary of evaluation metrics
    """
    # Load model
    pipeline, model_info = load_model(model_id)
    
    # Set default date range if not provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=180)  # 6 months of data
    
    # Get target column based on prediction target and timeframe
    target_column = f"return_{model_info.timeframe.value[0]}d"
    if model_info.timeframe == TimeFrame.SHORT:
        target_column = "return_3d"
    elif model_info.timeframe == TimeFrame.MEDIUM:
        target_column = "return_10d"
    elif model_info.timeframe == TimeFrame.LONG:
        target_column = "return_30d"
    
    # Create feature dataset
    df = await create_feature_dataset(
        db=db,
        start_date=start_date,
        end_date=end_date,
        min_trade_value=10000.0,
        max_trades=1000,
        include_target=True,
        forward_days=30  # Always include 30 days for all timeframes
    )
    
    if df.empty:
        raise ValueError("No data available for evaluation")
    
    # Drop rows with missing target values
    df = df.dropna(subset=[target_column])
    
    # For classification, convert target to binary
    if model_info.model_type == ModelType.CLASSIFICATION:
        df[target_column] = (df[target_column] > 0).astype(int)
    
    # Separate features and target
    X = df.drop(columns=[target_column, 'trade_id', 'transaction_date'])
    y = df[target_column]
    
    # Make predictions
    y_pred = pipeline.predict(X)
    
    # Calculate metrics
    metrics = {}
    if model_info.model_type == ModelType.REGRESSION:
        metrics = {
            'mse': mean_squared_error(y, y_pred),
            'rmse': np.sqrt(mean_squared_error(y, y_pred)),
            'mae': mean_absolute_error(y, y_pred),
            'r2': r2_score(y, y_pred)
        }
        
        # Add cross-validation scores
        cv = KFold(n_splits=cv_folds, shuffle=True, random_state=42)
        cv_scores = cross_val_score(pipeline, X, y, cv=cv, scoring='r2')
        metrics['cv_r2_mean'] = cv_scores.mean()
        metrics['cv_r2_std'] = cv_scores.std()
        
    else:  # Classification
        metrics = {
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, average='binary'),
            'recall': recall_score(y, y_pred, average='binary'),
            'f1_score': f1_score(y, y_pred, average='binary')
        }
        
        # Add ROC AUC if model supports predict_proba
        if hasattr(pipeline.named_steps['model'], 'predict_proba'):
            y_prob = pipeline.predict_proba(X)[:, 1]
            metrics['roc_auc'] = roc_auc_score(y, y_prob)
        
        # Add cross-validation scores
        cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=42)
        cv_scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1')
        metrics['cv_f1_mean'] = cv_scores.mean()
        metrics['cv_f1_std'] = cv_scores.std()
        
        # Add confusion matrix
        cm = confusion_matrix(y, y_pred)
        metrics['confusion_matrix'] = cm.tolist()
        
        # Add classification report
        report = classification_report(y, y_pred, output_dict=True)
        metrics['classification_report'] = report
    
    # Create evaluation results
    evaluation_results = {
        'model_id': model_id,
        'model_name': model_info.name,
        'model_type': model_info.model_type,
        'prediction_target': model_info.prediction_target,
        'timeframe': model_info.timeframe,
        'evaluation_date': datetime.utcnow().isoformat(),
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'samples_count': len(df),
        'metrics': metrics
    }
    
    # Save evaluation results
    if save_results:
        model_path = os.path.join(MODEL_DIR, model_id)
        eval_path = os.path.join(model_path, "evaluations")
        os.makedirs(eval_path, exist_ok=True)
        
        eval_file = os.path.join(
            eval_path, 
            f"eval_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        with open(eval_file, "w") as f:
            json.dump(evaluation_results, f, default=str)
    
    return evaluation_results


def generate_evaluation_plots(
    model_id: str,
    evaluation_results: Dict[str, Any],
    save_plots: bool = True
) -> Dict[str, str]:
    """
    Generate evaluation plots for a model
    
    Args:
        model_id: ID of the model
        evaluation_results: Evaluation results
        save_plots: Whether to save plots
        
    Returns:
        Dictionary of plot file paths
    """
    model_path = os.path.join(MODEL_DIR, model_id)
    plots_path = os.path.join(model_path, "plots")
    os.makedirs(plots_path, exist_ok=True)
    
    plot_files = {}
    
    # Generate plots based on model type
    if evaluation_results['model_type'] == ModelType.CLASSIFICATION:
        # Confusion matrix
        if 'confusion_matrix' in evaluation_results['metrics']:
            cm = np.array(evaluation_results['metrics']['confusion_matrix'])
            plt.figure(figsize=(8, 6))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
            plt.title(f"Confusion Matrix - {evaluation_results['model_name']}")
            plt.ylabel('True Label')
            plt.xlabel('Predicted Label')
            
            cm_file = os.path.join(plots_path, "confusion_matrix.png")
            plt.savefig(cm_file)
            plt.close()
            
            plot_files['confusion_matrix'] = cm_file
        
        # ROC curve
        if 'roc_auc' in evaluation_results['metrics']:
            # This would require the actual predictions and probabilities
            # We'll skip this for now as we don't have the raw data
            pass
    
    else:  # Regression
        # Actual vs Predicted
        # This would require the actual predictions
        # We'll skip this for now as we don't have the raw data
        pass
    
    return plot_files


def validate_prediction(
    prediction_value: float,
    prediction_target: PredictionTarget,
    model_type: ModelType,
    historical_data: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Validate a prediction against historical data
    
    Args:
        prediction_value: Predicted value
        prediction_target: Target of the prediction
        model_type: Type of model
        historical_data: Historical data for validation
        
    Returns:
        Dictionary of validation results
    """
    validation_results = {
        'is_valid': True,
        'confidence': 0.8,  # Default confidence
        'warnings': [],
        'context': {}
    }
    
    # Basic validation checks
    if prediction_target == PredictionTarget.PRICE_CHANGE:
        # Check if prediction is within reasonable bounds
        if abs(prediction_value) > 0.5:  # 50% price change
            validation_results['warnings'].append(
                "Predicted price change is unusually large"
            )
            validation_results['confidence'] *= 0.7
    
    elif prediction_target == PredictionTarget.PRICE_DIRECTION:
        # For binary classification, ensure value is 0 or 1
        if model_type == ModelType.CLASSIFICATION and prediction_value not in [0, 1]:
            validation_results['warnings'].append(
                "Invalid classification value, must be 0 or 1"
            )
            validation_results['is_valid'] = False
    
    # Validate against historical data if provided
    if historical_data is not None and not historical_data.empty:
        # Calculate historical statistics
        if prediction_target == PredictionTarget.PRICE_CHANGE:
            historical_mean = historical_data['return'].mean()
            historical_std = historical_data['return'].std()
            
            # Check if prediction is within 3 standard deviations
            z_score = abs(prediction_value - historical_mean) / max(historical_std, 0.001)
            validation_results['context']['z_score'] = z_score
            
            if z_score > 3:
                validation_results['warnings'].append(
                    f"Prediction is {z_score:.2f} standard deviations from historical mean"
                )
                validation_results['confidence'] *= 0.8
    
    return validation_results
