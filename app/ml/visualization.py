"""
Visualization module for machine learning models and predictions.
Creates interactive charts and visualizations for model results.
"""
import os
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional, Union
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, roc_curve, auc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from app.schemas.ml import (
    ModelType, PredictionTarget, TimeFrame, ModelInfo, 
    PredictionResult, FeatureImportance
)
from app.ml.model_training import MODEL_DIR
from app.core.config import settings


def create_feature_importance_chart(
    feature_importances: List[FeatureImportance],
    top_n: int = 15,
    title: str = "Feature Importance"
) -> Dict[str, Any]:
    """
    Create a feature importance chart
    
    Args:
        feature_importances: List of feature importances
        top_n: Number of top features to show
        title: Chart title
        
    Returns:
        Plotly figure as JSON
    """
    # Sort and limit to top N features
    sorted_importances = sorted(
        feature_importances, 
        key=lambda x: x.importance, 
        reverse=True
    )[:top_n]
    
    # Create dataframe
    df = pd.DataFrame([
        {"feature": fi.feature, "importance": fi.importance}
        for fi in sorted_importances
    ])
    
    # Create horizontal bar chart
    fig = px.bar(
        df,
        x="importance",
        y="feature",
        orientation="h",
        title=title,
        labels={"importance": "Importance", "feature": "Feature"},
        color="importance",
        color_continuous_scale="Viridis"
    )
    
    fig.update_layout(
        height=500,
        width=800,
        yaxis={"categoryorder": "total ascending"}
    )
    
    return json.loads(fig.to_json())


def create_prediction_history_chart(
    predictions: List[Dict[str, Any]],
    actual_values: Optional[List[float]] = None,
    title: str = "Prediction History"
) -> Dict[str, Any]:
    """
    Create a chart showing prediction history vs actual values
    
    Args:
        predictions: List of prediction results
        actual_values: List of actual values (optional)
        title: Chart title
        
    Returns:
        Plotly figure as JSON
    """
    # Create dataframe
    df = pd.DataFrame(predictions)
    
    # Add actual values if provided
    if actual_values and len(actual_values) == len(predictions):
        df["actual_value"] = actual_values
    
    # Convert dates to datetime
    df["created_at"] = pd.to_datetime(df["created_at"])
    
    # Sort by date
    df = df.sort_values("created_at")
    
    # Create line chart
    fig = go.Figure()
    
    # Add prediction line
    fig.add_trace(
        go.Scatter(
            x=df["created_at"],
            y=df["prediction_value"],
            mode="lines+markers",
            name="Predicted",
            line=dict(color="blue", width=2)
        )
    )
    
    # Add actual values if available
    if "actual_value" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["created_at"],
                y=df["actual_value"],
                mode="lines+markers",
                name="Actual",
                line=dict(color="green", width=2)
            )
        )
    
    # Add confidence interval if available
    if "prediction_probability" in df.columns:
        upper_bound = df["prediction_value"] + df["prediction_probability"]
        lower_bound = df["prediction_value"] - df["prediction_probability"]
        
        fig.add_trace(
            go.Scatter(
                x=df["created_at"],
                y=upper_bound,
                mode="lines",
                line=dict(width=0),
                showlegend=False
            )
        )
        
        fig.add_trace(
            go.Scatter(
                x=df["created_at"],
                y=lower_bound,
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(0, 0, 255, 0.2)",
                name="Confidence Interval"
            )
        )
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Value",
        height=500,
        width=900,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return json.loads(fig.to_json())


def create_model_comparison_chart(
    models: List[Dict[str, Any]],
    metric: str = "f1_score",
    title: str = "Model Comparison"
) -> Dict[str, Any]:
    """
    Create a chart comparing multiple models
    
    Args:
        models: List of model info with metrics
        metric: Metric to compare
        title: Chart title
        
    Returns:
        Plotly figure as JSON
    """
    # Create dataframe
    df = pd.DataFrame([
        {
            "model_name": m["name"],
            "model_type": m["model_type"],
            "metric_value": m["metrics"].get(metric, 0),
            "timeframe": m["timeframe"]
        }
        for m in models
        if "metrics" in m and metric in m["metrics"]
    ])
    
    if df.empty:
        # Return empty chart
        fig = go.Figure()
        fig.update_layout(
            title=f"No models with metric '{metric}' found",
            height=500,
            width=800
        )
        return json.loads(fig.to_json())
    
    # Create grouped bar chart
    fig = px.bar(
        df,
        x="model_name",
        y="metric_value",
        color="timeframe",
        barmode="group",
        title=f"{title}: {metric}",
        labels={
            "model_name": "Model",
            "metric_value": metric.replace("_", " ").title(),
            "timeframe": "Timeframe"
        }
    )
    
    fig.update_layout(
        height=500,
        width=800,
        xaxis={"categoryorder": "total descending"}
    )
    
    return json.loads(fig.to_json())


def create_confusion_matrix_chart(
    cm: List[List[int]],
    labels: Optional[List[str]] = None,
    title: str = "Confusion Matrix"
) -> Dict[str, Any]:
    """
    Create a confusion matrix chart
    
    Args:
        cm: Confusion matrix as 2D list
        labels: Class labels
        title: Chart title
        
    Returns:
        Plotly figure as JSON
    """
    # Convert to numpy array
    cm_array = np.array(cm)
    
    # Default labels if not provided
    if not labels:
        labels = ["Negative", "Positive"]
    
    # Create heatmap
    fig = px.imshow(
        cm_array,
        labels=dict(x="Predicted", y="Actual", color="Count"),
        x=labels,
        y=labels,
        text_auto=True,
        color_continuous_scale="Blues",
        title=title
    )
    
    fig.update_layout(
        height=500,
        width=500
    )
    
    return json.loads(fig.to_json())


def create_roc_curve_chart(
    fpr: List[float],
    tpr: List[float],
    roc_auc: float,
    title: str = "ROC Curve"
) -> Dict[str, Any]:
    """
    Create a ROC curve chart
    
    Args:
        fpr: False positive rates
        tpr: True positive rates
        roc_auc: Area under ROC curve
        title: Chart title
        
    Returns:
        Plotly figure as JSON
    """
    # Create figure
    fig = go.Figure()
    
    # Add ROC curve
    fig.add_trace(
        go.Scatter(
            x=fpr,
            y=tpr,
            mode="lines",
            name=f"ROC curve (AUC = {roc_auc:.3f})",
            line=dict(color="darkorange", width=2)
        )
    )
    
    # Add diagonal line (random classifier)
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Random",
            line=dict(color="navy", width=2, dash="dash")
        )
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="False Positive Rate",
        yaxis_title="True Positive Rate",
        height=500,
        width=500,
        xaxis=dict(range=[0, 1]),
        yaxis=dict(range=[0, 1.05])
    )
    
    return json.loads(fig.to_json())


def create_prediction_dashboard(
    prediction_result: PredictionResult,
    feature_importances: Optional[List[FeatureImportance]] = None,
    historical_predictions: Optional[List[Dict[str, Any]]] = None,
    historical_actuals: Optional[List[float]] = None
) -> Dict[str, Any]:
    """
    Create a complete prediction dashboard
    
    Args:
        prediction_result: Current prediction result
        feature_importances: Feature importances
        historical_predictions: Historical predictions
        historical_actuals: Historical actual values
        
    Returns:
        Dictionary of Plotly figures as JSON
    """
    dashboard = {}
    
    # Add prediction gauge
    fig_gauge = go.Figure()
    
    # Determine gauge settings based on prediction target
    if prediction_result.prediction_target == PredictionTarget.PRICE_CHANGE:
        # Price change gauge (-30% to +30%)
        fig_gauge.add_trace(go.Indicator(
            mode="gauge+number",
            value=prediction_result.prediction_value * 100,  # Convert to percentage
            title={"text": "Predicted Price Change (%)"},
            gauge={
                "axis": {"range": [-30, 30]},
                "bar": {"color": "darkblue"},
                "steps": [
                    {"range": [-30, -10], "color": "red"},
                    {"range": [-10, -3], "color": "orange"},
                    {"range": [-3, 3], "color": "lightgray"},
                    {"range": [3, 10], "color": "lightgreen"},
                    {"range": [10, 30], "color": "green"}
                ],
                "threshold": {
                    "line": {"color": "black", "width": 4},
                    "thickness": 0.75,
                    "value": prediction_result.prediction_value * 100
                }
            }
        ))
    elif prediction_result.prediction_target == PredictionTarget.PRICE_DIRECTION:
        # Direction gauge (0 to 1)
        fig_gauge.add_trace(go.Indicator(
            mode="gauge+number",
            value=prediction_result.prediction_value,
            title={"text": "Probability of Price Increase"},
            gauge={
                "axis": {"range": [0, 1]},
                "bar": {"color": "darkblue"},
                "steps": [
                    {"range": [0, 0.3], "color": "red"},
                    {"range": [0.3, 0.45], "color": "orange"},
                    {"range": [0.45, 0.55], "color": "lightgray"},
                    {"range": [0.55, 0.7], "color": "lightgreen"},
                    {"range": [0.7, 1], "color": "green"}
                ],
                "threshold": {
                    "line": {"color": "black", "width": 4},
                    "thickness": 0.75,
                    "value": prediction_result.prediction_value
                }
            }
        ))
    
    fig_gauge.update_layout(
        height=400,
        width=500
    )
    
    dashboard["gauge"] = json.loads(fig_gauge.to_json())
    
    # Add feature importance chart if available
    if feature_importances:
        dashboard["feature_importance"] = create_feature_importance_chart(
            feature_importances=feature_importances,
            title="Feature Importance for Prediction"
        )
    
    # Add historical predictions chart if available
    if historical_predictions:
        dashboard["history"] = create_prediction_history_chart(
            predictions=historical_predictions,
            actual_values=historical_actuals,
            title="Prediction History"
        )
    
    # Add feature contributions if available
    if prediction_result.feature_contributions:
        # Convert to FeatureImportance objects
        contributions = [
            FeatureImportance(feature=k, importance=v)
            for k, v in prediction_result.feature_contributions.items()
        ]
        
        dashboard["contributions"] = create_feature_importance_chart(
            feature_importances=contributions,
            title="Feature Contributions to Prediction"
        )
    
    return dashboard


def create_model_performance_dashboard(
    model_info: ModelInfo,
    evaluation_results: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a complete model performance dashboard
    
    Args:
        model_info: Model information
        evaluation_results: Evaluation results
        
    Returns:
        Dictionary of Plotly figures as JSON
    """
    dashboard = {}
    
    # Add metrics summary
    metrics = evaluation_results.get("metrics", {})
    
    # Create metrics table
    metrics_df = pd.DataFrame([
        {"Metric": k, "Value": v}
        for k, v in metrics.items()
        if not isinstance(v, (list, dict))
    ])
    
    fig_metrics = go.Figure(data=[
        go.Table(
            header=dict(
                values=["Metric", "Value"],
                fill_color="paleturquoise",
                align="left"
            ),
            cells=dict(
                values=[metrics_df["Metric"], metrics_df["Value"].round(4)],
                fill_color="lavender",
                align="left"
            )
        )
    ])
    
    fig_metrics.update_layout(
        title="Model Performance Metrics",
        height=400,
        width=500
    )
    
    dashboard["metrics_table"] = json.loads(fig_metrics.to_json())
    
    # Add confusion matrix if available
    if "confusion_matrix" in metrics:
        dashboard["confusion_matrix"] = create_confusion_matrix_chart(
            cm=metrics["confusion_matrix"],
            title="Confusion Matrix"
        )
    
    # Add feature importance chart if available
    if model_info.feature_importances:
        dashboard["feature_importance"] = create_feature_importance_chart(
            feature_importances=model_info.feature_importances,
            title="Model Feature Importance"
        )
    
    # Add cross-validation results if available
    if "cv_r2_mean" in metrics or "cv_f1_mean" in metrics:
        cv_metric = "cv_r2_mean" if "cv_r2_mean" in metrics else "cv_f1_mean"
        cv_std = "cv_r2_std" if "cv_r2_std" in metrics else "cv_f1_std"
        
        metric_name = "R²" if cv_metric == "cv_r2_mean" else "F1 Score"
        
        # Create bar chart with error bars
        fig_cv = go.Figure()
        
        fig_cv.add_trace(go.Bar(
            x=["Cross-Validation"],
            y=[metrics[cv_metric]],
            error_y=dict(
                type="data",
                array=[metrics[cv_std]],
                visible=True
            ),
            name=metric_name
        ))
        
        fig_cv.update_layout(
            title=f"Cross-Validation {metric_name}",
            xaxis_title="",
            yaxis_title=metric_name,
            height=400,
            width=500
        )
        
        dashboard["cross_validation"] = json.loads(fig_cv.to_json())
    
    return dashboard
