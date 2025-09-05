"""
CRUD operations for experiment metrics
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.experiment import ExperimentMetric
from app.schemas.experiment import ExperimentMetricCreate, ExperimentMetricUpdate
from app.utils.uuid import generate_uuid


class CRUDExperimentMetric:
    """CRUD operations for experiment metrics"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        obj_in: ExperimentMetricCreate
    ) -> ExperimentMetric:
        """
        Create a new experiment metric
        """
        db_obj = ExperimentMetric(
            id=generate_uuid(),
            experiment_id=experiment_id,
            name=obj_in.name,
            key=obj_in.key,
            description=obj_in.description,
            event_name=obj_in.event_name,
            is_primary=obj_in.is_primary,
            goal_type=obj_in.goal_type,
            goal_value=obj_in.goal_value,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get(
        self,
        db: AsyncSession,
        id: str
    ) -> Optional[ExperimentMetric]:
        """
        Get metric by ID
        """
        query = select(ExperimentMetric).where(ExperimentMetric.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_experiment(
        self,
        db: AsyncSession,
        experiment_id: str
    ) -> List[ExperimentMetric]:
        """
        Get all metrics for an experiment
        """
        query = select(ExperimentMetric).where(ExperimentMetric.experiment_id == experiment_id)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_key(
        self,
        db: AsyncSession,
        experiment_id: str,
        key: str
    ) -> Optional[ExperimentMetric]:
        """
        Get metric by experiment ID and key
        """
        query = select(ExperimentMetric).where(
            ExperimentMetric.experiment_id == experiment_id,
            ExperimentMetric.key == key
        )
        result = await db.execute(query)
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ExperimentMetric,
        obj_in: ExperimentMetricUpdate
    ) -> ExperimentMetric:
        """
        Update metric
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
        Delete metric
        """
        query = delete(ExperimentMetric).where(ExperimentMetric.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def set_primary(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        metric_id: str
    ) -> List[ExperimentMetric]:
        """
        Set a metric as primary and unset all others
        
        Args:
            experiment_id: ID of the experiment
            metric_id: ID of the metric to set as primary
            
        Returns:
            List of updated metrics
        """
        # Get all metrics for the experiment
        metrics = await self.get_by_experiment(db, experiment_id)
        
        # Update each metric
        updated_metrics = []
        for metric in metrics:
            metric.is_primary = (metric.id == metric_id)
            metric.updated_at = datetime.utcnow()
            db.add(metric)
            updated_metrics.append(metric)
            
        await db.commit()
        
        # Refresh all metrics
        for metric in updated_metrics:
            await db.refresh(metric)
            
        return updated_metrics


# Create singleton instance
experiment_metric = CRUDExperimentMetric()
