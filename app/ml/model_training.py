"""
Model training pipeline for machine learning models.
Trains models to predict market movements based on insider trading data.
"""
import os
import json
import uuid
import time
import pickle
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional, Union
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

# ML libraries
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split, cross_validate
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVR, SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, mean_squared_error, mean_absolute_error, r2_score
)
from xgboost import XGBRegressor, XGBClassifier

from app.ml.feature_engineering import create_feature_dataset
from app.schemas.ml import (
    ModelType, PredictionTarget, TimeFrame, ModelInfo, 
    ModelMetrics, FeatureImportance, TrainingRequest, TrainingResult
)
from app.core.config import settings
from app.core.logging import logger


# Define model directory
MODEL_DIR = os.path.join(settings.BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)


def get_model_class(model_type: ModelType, model_name: str = "random_forest"):
    """
    Get the appropriate model class based on type and name
    
    Args:
        model_type: Type of model (regression or classification)
        model_name: Name of the model algorithm
        
    Returns:
        Model class
    """
    if model_type == ModelType.REGRESSION:
        if model_name == "random_forest":
            return RandomForestRegressor
        elif model_name == "gradient_boosting":
            return GradientBoostingRegressor
        elif model_name == "linear":
            return LinearRegression
        elif model_name == "svr":
            return SVR
        elif model_name == "xgboost":
            return XGBRegressor
        else:
            return RandomForestRegressor
    else:  # Classification
        if model_name == "random_forest":
            return RandomForestClassifier
        elif model_name == "logistic":
            return LogisticRegression
        elif model_name == "svc":
            return SVC
        elif model_name == "xgboost":
            return XGBClassifier
        else:
            return RandomForestClassifier


def prepare_data(
    df: pd.DataFrame,
    target_column: str,
    model_type: ModelType,
    test_size: float = 0.2,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Prepare data for model training
    
    Args:
        df: DataFrame with features and target
        target_column: Name of the target column
        model_type: Type of model (regression or classification)
        test_size: Proportion of data to use for testing
        random_state: Random seed for reproducibility
        
    Returns:
        X_train, X_test, y_train, y_test
    """
    # Check if target column exists
    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in DataFrame")
    
    # Drop rows with missing target values
    df = df.dropna(subset=[target_column])
    
    # For classification, convert target to binary
    if model_type == ModelType.CLASSIFICATION:
        df[target_column] = (df[target_column] > 0).astype(int)
    
    # Separate features and target
    X = df.drop(columns=[target_column, 'trade_id', 'transaction_date'])
    y = df[target_column]
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    
    return X_train, X_test, y_train, y_test


def create_preprocessing_pipeline(X_train: pd.DataFrame) -> ColumnTransformer:
    """
    Create a preprocessing pipeline for the data
    
    Args:
        X_train: Training features
        
    Returns:
        ColumnTransformer for preprocessing
    """
    # Identify numeric and categorical columns
    numeric_features = X_train.select_dtypes(include=['int64', 'float64']).columns
    categorical_features = X_train.select_dtypes(include=['object', 'category']).columns
    
    # Create preprocessing pipelines
    numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
        ('onehot', OneHotEncoder(handle_unknown='ignore'))
    ])
    
    # Combine preprocessing steps
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numeric_features),
            ('cat', categorical_transformer, categorical_features)
        ]
    )
    
    return preprocessor


def train_model(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    model_type: ModelType,
    model_name: str = "random_forest",
    hyperparameters: Dict[str, Any] = None
) -> Tuple[Pipeline, Dict[str, Any], List[FeatureImportance]]:
    """
    Train a model with the given data
    
    Args:
        X_train: Training features
        y_train: Training target
        X_test: Test features
        y_test: Test target
        model_type: Type of model (regression or classification)
        model_name: Name of the model algorithm
        hyperparameters: Hyperparameters for the model
        
    Returns:
        Trained model pipeline, metrics, feature importances
    """
    # Create preprocessing pipeline
    preprocessor = create_preprocessing_pipeline(X_train)
    
    # Get model class
    model_class = get_model_class(model_type, model_name)
    
    # Set default hyperparameters if not provided
    if hyperparameters is None:
        if model_name == "random_forest":
            hyperparameters = {
                'n_estimators': 100,
                'max_depth': None,
                'min_samples_split': 2,
                'min_samples_leaf': 1,
                'random_state': 42
            }
        elif model_name in ["gradient_boosting", "xgboost"]:
            hyperparameters = {
                'n_estimators': 100,
                'learning_rate': 0.1,
                'max_depth': 3,
                'random_state': 42
            }
        else:
            hyperparameters = {'random_state': 42}
    
    # Create model instance
    model = model_class(**hyperparameters)
    
    # Create full pipeline
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('model', model)
    ])
    
    # Train the model
    start_time = time.time()
    pipeline.fit(X_train, y_train)
    training_time = time.time() - start_time
    
    # Make predictions
    y_pred = pipeline.predict(X_test)
    
    # Calculate metrics
    metrics = {}
    if model_type == ModelType.REGRESSION:
        metrics = {
            'mse': mean_squared_error(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'mae': mean_absolute_error(y_test, y_pred),
            'r2': r2_score(y_test, y_pred)
        }
    else:  # Classification
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='binary'),
            'recall': recall_score(y_test, y_pred, average='binary'),
            'f1_score': f1_score(y_test, y_pred, average='binary')
        }
        
        # Add ROC AUC if model supports predict_proba
        if hasattr(model, 'predict_proba'):
            y_prob = pipeline.predict_proba(X_test)[:, 1]
            metrics['roc_auc'] = roc_auc_score(y_test, y_prob)
    
    # Get feature importances if available
    feature_importances = []
    if hasattr(pipeline.named_steps['model'], 'feature_importances_'):
        # Get feature names after preprocessing
        feature_names = []
        for name, transformer, features in preprocessor.transformers_:
            if name == 'cat':
                # For categorical features, get the one-hot encoded feature names
                for i, feature in enumerate(features):
                    categories = transformer.named_steps['onehot'].categories_[i]
                    for category in categories:
                        feature_names.append(f"{feature}_{category}")
            else:
                # For numeric features, use the original feature names
                feature_names.extend(features)
        
        # Get importances
        importances = pipeline.named_steps['model'].feature_importances_
        
        # Create feature importance objects
        for feature, importance in zip(feature_names, importances):
            feature_importances.append(
                FeatureImportance(feature=feature, importance=float(importance))
            )
        
        # Sort by importance
        feature_importances.sort(key=lambda x: x.importance, reverse=True)
    
    return pipeline, metrics, feature_importances


def save_model(
    pipeline: Pipeline,
    model_info: ModelInfo,
    metrics: Dict[str, Any],
    feature_importances: List[FeatureImportance]
) -> str:
    """
    Save a trained model to disk
    
    Args:
        pipeline: Trained model pipeline
        model_info: Model information
        metrics: Model metrics
        feature_importances: Feature importances
        
    Returns:
        Path to saved model
    """
    # Create model directory if it doesn't exist
    model_path = os.path.join(MODEL_DIR, model_info.id)
    os.makedirs(model_path, exist_ok=True)
    
    # Save model pipeline
    with open(os.path.join(model_path, "model.pkl"), "wb") as f:
        pickle.dump(pipeline, f)
    
    # Save model info
    with open(os.path.join(model_path, "info.json"), "w") as f:
        json.dump(model_info.dict(), f, default=str)
    
    # Save metrics
    with open(os.path.join(model_path, "metrics.json"), "w") as f:
        json.dump(metrics, f)
    
    # Save feature importances
    with open(os.path.join(model_path, "feature_importances.json"), "w") as f:
        json.dump([fi.dict() for fi in feature_importances], f)
    
    return model_path


def load_model(model_id: str) -> Tuple[Pipeline, ModelInfo]:
    """
    Load a trained model from disk
    
    Args:
        model_id: ID of the model to load
        
    Returns:
        Loaded model pipeline and model info
    """
    model_path = os.path.join(MODEL_DIR, model_id)
    
    # Check if model exists
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model with ID {model_id} not found")
    
    # Load model pipeline
    with open(os.path.join(model_path, "model.pkl"), "rb") as f:
        pipeline = pickle.load(f)
    
    # Load model info
    with open(os.path.join(model_path, "info.json"), "r") as f:
        model_info_dict = json.load(f)
        model_info = ModelInfo(**model_info_dict)
    
    return pipeline, model_info


async def train_and_save_model(
    db: AsyncSession,
    request: TrainingRequest
) -> TrainingResult:
    """
    Train and save a model based on the request
    
    Args:
        db: Database session
        request: Training request
        
    Returns:
        Training result
    """
    # Generate model ID
    model_id = str(uuid.uuid4())
    
    # Get target column based on prediction target and timeframe
    target_column = f"return_{request.timeframe.value[0]}d"
    if request.timeframe == TimeFrame.SHORT:
        target_column = "return_3d"
    elif request.timeframe == TimeFrame.MEDIUM:
        target_column = "return_10d"
    elif request.timeframe == TimeFrame.LONG:
        target_column = "return_30d"
    
    # Create feature dataset
    logger.info(f"Creating feature dataset for model {model_id}")
    df = await create_feature_dataset(
        db=db,
        start_date=request.start_date,
        end_date=request.end_date,
        min_trade_value=request.min_trade_value,
        max_trades=request.max_trades,
        include_target=True,
        forward_days=30  # Always include 30 days for all timeframes
    )
    
    if df.empty:
        raise ValueError("No data available for training")
    
    # Prepare data
    logger.info(f"Preparing data for model {model_id}")
    X_train, X_test, y_train, y_test = prepare_data(
        df=df,
        target_column=target_column,
        model_type=request.model_type,
        test_size=request.test_size
    )
    
    # Train model
    logger.info(f"Training model {model_id}")
    start_time = time.time()
    pipeline, metrics, feature_importances = train_model(
        X_train=X_train,
        y_train=y_train,
        X_test=X_test,
        y_test=y_test,
        model_type=request.model_type,
        model_name=request.name.lower(),
        hyperparameters=request.hyperparameters
    )
    training_time = time.time() - start_time
    
    # Create model info
    model_info = ModelInfo(
        id=model_id,
        name=request.name,
        description=request.description,
        model_type=request.model_type,
        prediction_target=request.prediction_target,
        timeframe=request.timeframe,
        features=X_train.columns.tolist(),
        feature_importances=feature_importances,
        metrics=ModelMetrics(**metrics),
        created_at=datetime.utcnow(),
        version="1.0.0",
        is_active=True
    )
    
    # Save model
    logger.info(f"Saving model {model_id}")
    model_path = save_model(
        pipeline=pipeline,
        model_info=model_info,
        metrics=metrics,
        feature_importances=feature_importances
    )
    
    # Create training result
    result = TrainingResult(
        model_info=model_info,
        training_time=training_time,
        samples_count=len(df),
        feature_count=len(X_train.columns),
        test_metrics=ModelMetrics(**metrics),
        hyperparameters=request.hyperparameters or {},
        is_deployed=True
    )
    
    return result
