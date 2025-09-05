"""
CRUD operations for A/B testing experiments
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Tuple, Union

from fastapi.encoders import jsonable_encoder
from sqlalchemy import and_, or_, func, desc, select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.experiment import (
    Experiment, ExperimentVariant, ExperimentMetric,
    ExperimentExposure, ExperimentEvent, ExperimentStatus
)
from app.schemas.experiment import (
    ExperimentCreate, ExperimentUpdate,
    ExperimentVariantCreate, ExperimentVariantUpdate,
    ExperimentMetricCreate, ExperimentMetricUpdate,
    ExperimentFilter
)
from app.utils.uuid import generate_uuid


class CRUDExperiment:
    """CRUD operations for experiments"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: ExperimentCreate,
        created_by: Optional[int] = None
    ) -> Experiment:
        """
        Create a new experiment with variants and metrics
        """
        # Create experiment
        db_obj = Experiment(
            id=generate_uuid(),
            name=obj_in.name,
            description=obj_in.description,
            key=obj_in.key,
            type=obj_in.type,
            status=obj_in.status,
            start_date=obj_in.start_date,
            end_date=obj_in.end_date,
            sample_size=obj_in.sample_size,
            user_targeting=obj_in.user_targeting,
            created_by=created_by,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(db_obj)
        await db.flush()
        
        # Create variants
        for variant_in in obj_in.variants:
            variant = ExperimentVariant(
                id=generate_uuid(),
                experiment_id=db_obj.id,
                name=variant_in.name,
                key=variant_in.key,
                description=variant_in.description,
                is_control=variant_in.is_control,
                traffic_allocation=variant_in.traffic_allocation,
                configuration=variant_in.configuration,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(variant)
        
        # Create metrics if provided
        if obj_in.metrics:
            for metric_in in obj_in.metrics:
                metric = ExperimentMetric(
                    id=generate_uuid(),
                    experiment_id=db_obj.id,
                    name=metric_in.name,
                    key=metric_in.key,
                    description=metric_in.description,
                    event_name=metric_in.event_name,
                    is_primary=metric_in.is_primary,
                    goal_type=metric_in.goal_type,
                    goal_value=metric_in.goal_value,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                db.add(metric)
        
        await db.commit()
        await db.refresh(db_obj)
        
        # Load relationships
        query = select(Experiment).where(Experiment.id == db_obj.id)
        query = query.options(
            joinedload(Experiment.variants),
            joinedload(Experiment.metrics)
        )
        result = await db.execute(query)
        db_obj = result.scalars().first()
        
        return db_obj
    
    async def get(
        self,
        db: AsyncSession,
        id: str,
        load_relationships: bool = True
    ) -> Optional[Experiment]:
        """
        Get experiment by ID
        """
        query = select(Experiment).where(Experiment.id == id)
        
        if load_relationships:
            query = query.options(
                joinedload(Experiment.variants),
                joinedload(Experiment.metrics)
            )
            
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_key(
        self,
        db: AsyncSession,
        key: str,
        load_relationships: bool = True
    ) -> Optional[Experiment]:
        """
        Get experiment by key
        """
        query = select(Experiment).where(Experiment.key == key)
        
        if load_relationships:
            query = query.options(
                joinedload(Experiment.variants),
                joinedload(Experiment.metrics)
            )
            
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        load_relationships: bool = True
    ) -> List[Experiment]:
        """
        Get multiple experiments
        """
        query = select(Experiment).offset(skip).limit(limit).order_by(desc(Experiment.created_at))
        
        if load_relationships:
            query = query.options(
                joinedload(Experiment.variants),
                joinedload(Experiment.metrics)
            )
            
        result = await db.execute(query)
        return result.scalars().all()
    
    async def search(
        self,
        db: AsyncSession,
        *,
        filter_params: ExperimentFilter,
        skip: int = 0,
        limit: int = 100,
        load_relationships: bool = True
    ) -> List[Experiment]:
        """
        Search experiments with filters
        """
        query = select(Experiment)
        
        # Apply filters
        if filter_params.status:
            query = query.where(Experiment.status.in_(filter_params.status))
            
        if filter_params.type:
            query = query.where(Experiment.type.in_(filter_params.type))
            
        if filter_params.created_by is not None:
            query = query.where(Experiment.created_by == filter_params.created_by)
            
        if filter_params.search_term:
            search_term = f"%{filter_params.search_term}%"
            query = query.where(
                or_(
                    Experiment.name.ilike(search_term),
                    Experiment.description.ilike(search_term),
                    Experiment.key.ilike(search_term)
                )
            )
            
        if filter_params.start_date_from:
            query = query.where(Experiment.start_date >= filter_params.start_date_from)
            
        if filter_params.start_date_to:
            query = query.where(Experiment.start_date <= filter_params.start_date_to)
            
        if filter_params.end_date_from:
            query = query.where(Experiment.end_date >= filter_params.end_date_from)
            
        if filter_params.end_date_to:
            query = query.where(Experiment.end_date <= filter_params.end_date_to)
        
        # Apply pagination and ordering
        query = query.offset(skip).limit(limit).order_by(desc(Experiment.created_at))
        
        # Load relationships if requested
        if load_relationships:
            query = query.options(
                joinedload(Experiment.variants),
                joinedload(Experiment.metrics)
            )
            
        result = await db.execute(query)
        return result.scalars().all()
    
    async def count(
        self,
        db: AsyncSession,
        *,
        filter_params: Optional[ExperimentFilter] = None
    ) -> int:
        """
        Count experiments with filters
        """
        query = select(func.count(Experiment.id))
        
        # Apply filters if provided
        if filter_params:
            if filter_params.status:
                query = query.where(Experiment.status.in_(filter_params.status))
                
            if filter_params.type:
                query = query.where(Experiment.type.in_(filter_params.type))
                
            if filter_params.created_by is not None:
                query = query.where(Experiment.created_by == filter_params.created_by)
                
            if filter_params.search_term:
                search_term = f"%{filter_params.search_term}%"
                query = query.where(
                    or_(
                        Experiment.name.ilike(search_term),
                        Experiment.description.ilike(search_term),
                        Experiment.key.ilike(search_term)
                    )
                )
                
            if filter_params.start_date_from:
                query = query.where(Experiment.start_date >= filter_params.start_date_from)
                
            if filter_params.start_date_to:
                query = query.where(Experiment.start_date <= filter_params.start_date_to)
                
            if filter_params.end_date_from:
                query = query.where(Experiment.end_date >= filter_params.end_date_from)
                
            if filter_params.end_date_to:
                query = query.where(Experiment.end_date <= filter_params.end_date_to)
        
        result = await db.execute(query)
        return result.scalar()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: Experiment,
        obj_in: ExperimentUpdate
    ) -> Experiment:
        """
        Update experiment
        """
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.dict(exclude_unset=True)
        
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
                
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def delete(
        self,
        db: AsyncSession,
        *,
        id: str
    ) -> bool:
        """
        Delete experiment
        """
        query = delete(Experiment).where(Experiment.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def start_experiment(
        self,
        db: AsyncSession,
        *,
        db_obj: Experiment,
        start_date: Optional[datetime] = None
    ) -> Experiment:
        """
        Start an experiment
        """
        if db_obj.status != ExperimentStatus.DRAFT and db_obj.status != ExperimentStatus.PAUSED:
            raise ValueError(f"Cannot start experiment with status {db_obj.status}")
        
        db_obj.status = ExperimentStatus.RUNNING
        db_obj.start_date = start_date or datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def pause_experiment(
        self,
        db: AsyncSession,
        *,
        db_obj: Experiment
    ) -> Experiment:
        """
        Pause an experiment
        """
        if db_obj.status != ExperimentStatus.RUNNING:
            raise ValueError(f"Cannot pause experiment with status {db_obj.status}")
        
        db_obj.status = ExperimentStatus.PAUSED
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def complete_experiment(
        self,
        db: AsyncSession,
        *,
        db_obj: Experiment,
        end_date: Optional[datetime] = None
    ) -> Experiment:
        """
        Complete an experiment
        """
        if db_obj.status != ExperimentStatus.RUNNING and db_obj.status != ExperimentStatus.PAUSED:
            raise ValueError(f"Cannot complete experiment with status {db_obj.status}")
        
        db_obj.status = ExperimentStatus.COMPLETED
        db_obj.end_date = end_date or datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def archive_experiment(
        self,
        db: AsyncSession,
        *,
        db_obj: Experiment
    ) -> Experiment:
        """
        Archive an experiment
        """
        if db_obj.status != ExperimentStatus.COMPLETED:
            raise ValueError(f"Cannot archive experiment with status {db_obj.status}")
        
        db_obj.status = ExperimentStatus.ARCHIVED
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj


# Create singleton instance
experiment = CRUDExperiment()
