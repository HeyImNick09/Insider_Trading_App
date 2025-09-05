"""
CRUD operations for experiment events
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from sqlalchemy import select, delete, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.experiment import ExperimentEvent
from app.schemas.experiment import ExperimentEventCreate
from app.utils.uuid import generate_uuid


class CRUDExperimentEvent:
    """CRUD operations for experiment events"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        event_name: str,
        variant_id: Optional[str] = None,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        event_value: Optional[float] = None,
        event_data: Optional[Dict[str, Any]] = None
    ) -> ExperimentEvent:
        """
        Create a new experiment event
        
        Args:
            experiment_id: ID of the experiment
            event_name: Name of the event
            variant_id: ID of the variant (optional)
            user_id: ID of the user (optional)
            session_id: ID of the session (optional)
            event_value: Value associated with the event (optional)
            event_data: Additional data about the event (optional)
            
        Returns:
            Created event
        """
        # Either user_id or session_id must be provided
        if user_id is None and session_id is None:
            raise ValueError("Either user_id or session_id must be provided")
        
        db_obj = ExperimentEvent(
            id=generate_uuid(),
            experiment_id=experiment_id,
            variant_id=variant_id,
            user_id=user_id,
            session_id=session_id,
            event_name=event_name,
            event_value=event_value,
            event_data=event_data,
            created_at=datetime.utcnow()
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get(
        self,
        db: AsyncSession,
        id: str
    ) -> Optional[ExperimentEvent]:
        """
        Get event by ID
        """
        query = select(ExperimentEvent).where(ExperimentEvent.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_experiment(
        self,
        db: AsyncSession,
        experiment_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentEvent]:
        """
        Get all events for an experiment
        """
        query = select(ExperimentEvent).where(
            ExperimentEvent.experiment_id == experiment_id
        ).order_by(
            desc(ExperimentEvent.created_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_variant(
        self,
        db: AsyncSession,
        variant_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentEvent]:
        """
        Get all events for a variant
        """
        query = select(ExperimentEvent).where(
            ExperimentEvent.variant_id == variant_id
        ).order_by(
            desc(ExperimentEvent.created_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentEvent]:
        """
        Get all events for a user
        """
        query = select(ExperimentEvent).where(
            ExperimentEvent.user_id == user_id
        ).order_by(
            desc(ExperimentEvent.created_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_session(
        self,
        db: AsyncSession,
        session_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentEvent]:
        """
        Get all events for a session
        """
        query = select(ExperimentEvent).where(
            ExperimentEvent.session_id == session_id
        ).order_by(
            desc(ExperimentEvent.created_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def count_by_experiment_and_event(
        self,
        db: AsyncSession,
        experiment_id: str,
        event_name: str
    ) -> Dict[str, int]:
        """
        Count events by variant for an experiment and event name
        
        Returns:
            Dict mapping variant IDs to event counts
        """
        query = select(
            ExperimentEvent.variant_id,
            func.count(ExperimentEvent.id).label("count")
        ).where(
            ExperimentEvent.experiment_id == experiment_id,
            ExperimentEvent.event_name == event_name
        ).group_by(
            ExperimentEvent.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: row[1] for row in result}
    
    async def count_unique_users_by_event(
        self,
        db: AsyncSession,
        experiment_id: str,
        event_name: str
    ) -> Dict[str, int]:
        """
        Count unique users by variant for an experiment and event name
        
        Returns:
            Dict mapping variant IDs to user counts
        """
        query = select(
            ExperimentEvent.variant_id,
            func.count(func.distinct(ExperimentEvent.user_id)).label("count")
        ).where(
            ExperimentEvent.experiment_id == experiment_id,
            ExperimentEvent.event_name == event_name,
            ExperimentEvent.user_id.isnot(None)
        ).group_by(
            ExperimentEvent.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: row[1] for row in result}
    
    async def sum_event_values(
        self,
        db: AsyncSession,
        experiment_id: str,
        event_name: str
    ) -> Dict[str, float]:
        """
        Sum event values by variant for an experiment and event name
        
        Returns:
            Dict mapping variant IDs to sum of event values
        """
        query = select(
            ExperimentEvent.variant_id,
            func.sum(ExperimentEvent.event_value).label("sum")
        ).where(
            ExperimentEvent.experiment_id == experiment_id,
            ExperimentEvent.event_name == event_name,
            ExperimentEvent.event_value.isnot(None)
        ).group_by(
            ExperimentEvent.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: float(row[1]) for row in result}
    
    async def avg_event_values(
        self,
        db: AsyncSession,
        experiment_id: str,
        event_name: str
    ) -> Dict[str, float]:
        """
        Average event values by variant for an experiment and event name
        
        Returns:
            Dict mapping variant IDs to average of event values
        """
        query = select(
            ExperimentEvent.variant_id,
            func.avg(ExperimentEvent.event_value).label("avg")
        ).where(
            ExperimentEvent.experiment_id == experiment_id,
            ExperimentEvent.event_name == event_name,
            ExperimentEvent.event_value.isnot(None)
        ).group_by(
            ExperimentEvent.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: float(row[1]) for row in result}


# Create singleton instance
experiment_event = CRUDExperimentEvent()
