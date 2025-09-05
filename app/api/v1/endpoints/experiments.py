"""
API endpoints for A/B testing experiments
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN, HTTP_409_CONFLICT

from app.api.deps import get_db
from app.middleware.auth import has_permission, get_current_user, get_current_user_optional
from app.models.user import User, Permission
from app.crud.crud_experiment import experiment
from app.crud.crud_experiment_variant import experiment_variant
from app.crud.crud_experiment_metric import experiment_metric
from app.core.ab_testing import ab_testing
from app.schemas.experiment import (
    Experiment, ExperimentCreate, ExperimentUpdate,
    ExperimentVariant, ExperimentVariantCreate, ExperimentVariantUpdate,
    ExperimentMetric, ExperimentMetricCreate, ExperimentMetricUpdate,
    ExperimentFilter, ExperimentAssignment, ExperimentStatus
)

router = APIRouter()


@router.post("/", response_model=Experiment)
async def create_experiment(
    experiment_in: ExperimentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Create a new experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment with same key already exists
    existing = await experiment.get_by_key(db, key=experiment_in.key)
    if existing:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Experiment with key '{experiment_in.key}' already exists",
        )
        
    return await experiment.create(db, obj_in=experiment_in, created_by=current_user.id)


@router.get("/", response_model=List[Experiment])
async def list_experiments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_EXPERIMENTS)),
    status: Optional[List[ExperimentStatus]] = Query(None),
    type: Optional[List[str]] = Query(None),
    search_term: Optional[str] = Query(None),
    created_by: Optional[int] = Query(None),
    start_date_from: Optional[datetime] = Query(None),
    start_date_to: Optional[datetime] = Query(None),
    end_date_from: Optional[datetime] = Query(None),
    end_date_to: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    """
    List experiments with filtering and pagination.
    
    Requires VIEW_EXPERIMENTS permission.
    """
    # Create filter
    filter_params = ExperimentFilter(
        status=status,
        type=type,
        search_term=search_term,
        created_by=created_by,
        start_date_from=start_date_from,
        start_date_to=start_date_to,
        end_date_from=end_date_from,
        end_date_to=end_date_to,
    )
    
    # Get experiments
    experiments = await experiment.search(
        db,
        filter_params=filter_params,
        skip=skip,
        limit=limit,
    )
    
    return experiments


@router.get("/{experiment_id}", response_model=Experiment)
async def get_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to get"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_EXPERIMENTS)),
):
    """
    Get a specific experiment by ID.
    
    Requires VIEW_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    return db_obj


@router.put("/{experiment_id}", response_model=Experiment)
async def update_experiment(
    experiment_in: ExperimentUpdate,
    experiment_id: str = Path(..., title="The ID of the experiment to update"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Update an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    return await experiment.update(db, db_obj=db_obj, obj_in=experiment_in)


@router.delete("/{experiment_id}")
async def delete_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Delete an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow deleting draft experiments
    if db_obj.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot delete experiment with status {db_obj.status}. Only draft experiments can be deleted.",
        )
        
    success = await experiment.delete(db, id=experiment_id)
    
    if success:
        return {"message": "Experiment deleted successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )


@router.post("/{experiment_id}/start")
async def start_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to start"),
    start_date: Optional[datetime] = Body(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Start an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    try:
        updated = await experiment.start_experiment(db, db_obj=db_obj, start_date=start_date)
        return {"message": "Experiment started successfully", "status": updated.status}
    except ValueError as e:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=str(e),
        )


@router.post("/{experiment_id}/pause")
async def pause_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to pause"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Pause an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    try:
        updated = await experiment.pause_experiment(db, db_obj=db_obj)
        return {"message": "Experiment paused successfully", "status": updated.status}
    except ValueError as e:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=str(e),
        )


@router.post("/{experiment_id}/complete")
async def complete_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to complete"),
    end_date: Optional[datetime] = Body(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Complete an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    try:
        updated = await experiment.complete_experiment(db, db_obj=db_obj, end_date=end_date)
        return {"message": "Experiment completed successfully", "status": updated.status}
    except ValueError as e:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=str(e),
        )


@router.post("/{experiment_id}/archive")
async def archive_experiment(
    experiment_id: str = Path(..., title="The ID of the experiment to archive"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Archive an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    try:
        updated = await experiment.archive_experiment(db, db_obj=db_obj)
        return {"message": "Experiment archived successfully", "status": updated.status}
    except ValueError as e:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=str(e),
        )


# Variant endpoints
@router.post("/{experiment_id}/variants", response_model=ExperimentVariant)
async def create_variant(
    variant_in: ExperimentVariantCreate,
    experiment_id: str = Path(..., title="The ID of the experiment"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Create a new variant for an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow adding variants to draft experiments
    if db_obj.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot add variants to experiment with status {db_obj.status}. Only draft experiments can be modified.",
        )
        
    # Check if variant with same key already exists
    existing = await experiment_variant.get_by_key(db, experiment_id=experiment_id, key=variant_in.key)
    if existing:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Variant with key '{variant_in.key}' already exists for this experiment",
        )
        
    return await experiment_variant.create(db, experiment_id=experiment_id, obj_in=variant_in)


@router.put("/{experiment_id}/variants/{variant_id}", response_model=ExperimentVariant)
async def update_variant(
    variant_in: ExperimentVariantUpdate,
    experiment_id: str = Path(..., title="The ID of the experiment"),
    variant_id: str = Path(..., title="The ID of the variant to update"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Update a variant.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_exp = await experiment.get(db, id=experiment_id)
    if not db_exp:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow updating variants of draft experiments
    if db_exp.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot update variants of experiment with status {db_exp.status}. Only draft experiments can be modified.",
        )
        
    # Check if variant exists
    db_obj = await experiment_variant.get(db, id=variant_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )
        
    # Check if variant belongs to experiment
    if db_obj.experiment_id != experiment_id:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Variant not found in this experiment",
        )
        
    return await experiment_variant.update(db, db_obj=db_obj, obj_in=variant_in)


@router.delete("/{experiment_id}/variants/{variant_id}")
async def delete_variant(
    experiment_id: str = Path(..., title="The ID of the experiment"),
    variant_id: str = Path(..., title="The ID of the variant to delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Delete a variant.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_exp = await experiment.get(db, id=experiment_id)
    if not db_exp:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow deleting variants from draft experiments
    if db_exp.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot delete variants from experiment with status {db_exp.status}. Only draft experiments can be modified.",
        )
        
    # Check if variant exists
    db_obj = await experiment_variant.get(db, id=variant_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )
        
    # Check if variant belongs to experiment
    if db_obj.experiment_id != experiment_id:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Variant not found in this experiment",
        )
        
    # Check if it's the only variant
    variants = await experiment_variant.get_by_experiment(db, experiment_id=experiment_id)
    if len(variants) <= 1:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail="Cannot delete the only variant of an experiment",
        )
        
    # Check if it's the control variant
    if db_obj.is_control:
        # Check if there's another control variant
        has_other_control = False
        for v in variants:
            if v.id != variant_id and v.is_control:
                has_other_control = True
                break
                
        if not has_other_control:
            raise HTTPException(
                status_code=HTTP_409_CONFLICT,
                detail="Cannot delete the only control variant of an experiment",
            )
        
    success = await experiment_variant.delete(db, id=variant_id)
    
    if success:
        return {"message": "Variant deleted successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )


# Metric endpoints
@router.post("/{experiment_id}/metrics", response_model=ExperimentMetric)
async def create_metric(
    metric_in: ExperimentMetricCreate,
    experiment_id: str = Path(..., title="The ID of the experiment"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Create a new metric for an experiment.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_obj = await experiment.get(db, id=experiment_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow adding metrics to draft experiments
    if db_obj.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot add metrics to experiment with status {db_obj.status}. Only draft experiments can be modified.",
        )
        
    # Check if metric with same key already exists
    existing = await experiment_metric.get_by_key(db, experiment_id=experiment_id, key=metric_in.key)
    if existing:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Metric with key '{metric_in.key}' already exists for this experiment",
        )
        
    return await experiment_metric.create(db, experiment_id=experiment_id, obj_in=metric_in)


@router.put("/{experiment_id}/metrics/{metric_id}", response_model=ExperimentMetric)
async def update_metric(
    metric_in: ExperimentMetricUpdate,
    experiment_id: str = Path(..., title="The ID of the experiment"),
    metric_id: str = Path(..., title="The ID of the metric to update"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Update a metric.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_exp = await experiment.get(db, id=experiment_id)
    if not db_exp:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow updating metrics of draft experiments
    if db_exp.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot update metrics of experiment with status {db_exp.status}. Only draft experiments can be modified.",
        )
        
    # Check if metric exists
    db_obj = await experiment_metric.get(db, id=metric_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Metric not found",
        )
        
    # Check if metric belongs to experiment
    if db_obj.experiment_id != experiment_id:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Metric not found in this experiment",
        )
        
    return await experiment_metric.update(db, db_obj=db_obj, obj_in=metric_in)


@router.delete("/{experiment_id}/metrics/{metric_id}")
async def delete_metric(
    experiment_id: str = Path(..., title="The ID of the experiment"),
    metric_id: str = Path(..., title="The ID of the metric to delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_EXPERIMENTS)),
):
    """
    Delete a metric.
    
    Requires MANAGE_EXPERIMENTS permission.
    """
    # Check if experiment exists
    db_exp = await experiment.get(db, id=experiment_id)
    if not db_exp:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Experiment not found",
        )
        
    # Only allow deleting metrics from draft experiments
    if db_exp.status != ExperimentStatus.DRAFT:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail=f"Cannot delete metrics from experiment with status {db_exp.status}. Only draft experiments can be modified.",
        )
        
    # Check if metric exists
    db_obj = await experiment_metric.get(db, id=metric_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Metric not found",
        )
        
    # Check if metric belongs to experiment
    if db_obj.experiment_id != experiment_id:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Metric not found in this experiment",
        )
        
    success = await experiment_metric.delete(db, id=metric_id)
    
    if success:
        return {"message": "Metric deleted successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Metric not found",
        )


# Assignment endpoints
@router.get("/assignment/{experiment_key}", response_model=ExperimentAssignment)
async def get_assignment(
    experiment_key: str = Path(..., title="The key of the experiment"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
    session_id: Optional[str] = Query(None),
    record_exposure: bool = Query(True),
):
    """
    Get experiment assignment for the current user or session.
    """
    # Get user ID or session ID
    user_id = current_user.id if current_user else None
    
    # Either user_id or session_id must be provided
    if user_id is None and session_id is None:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Either user authentication or session_id must be provided",
        )
    
    # Get assignment
    assignment = await ab_testing.get_assignment(
        db,
        experiment_key=experiment_key,
        user_id=user_id,
        session_id=session_id,
        record_exposure=record_exposure
    )
    
    if not assignment:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"No active experiment found with key '{experiment_key}'",
        )
        
    return assignment


@router.post("/track/{experiment_key}/{event_name}")
async def track_event(
    experiment_key: str = Path(..., title="The key of the experiment"),
    event_name: str = Path(..., title="The name of the event to track"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
    session_id: Optional[str] = Query(None),
    event_value: Optional[float] = Query(None),
    event_data: Optional[Dict[str, Any]] = Body(None),
):
    """
    Track an event for an experiment.
    """
    # Get user ID or session ID
    user_id = current_user.id if current_user else None
    
    # Either user_id or session_id must be provided
    if user_id is None and session_id is None:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Either user authentication or session_id must be provided",
        )
    
    # Track event
    success = await ab_testing.track_event(
        db,
        experiment_key=experiment_key,
        event_name=event_name,
        user_id=user_id,
        session_id=session_id,
        event_value=event_value,
        event_data=event_data
    )
    
    if not success:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"No active experiment found with key '{experiment_key}'",
        )
        
    return {"message": "Event tracked successfully"}
