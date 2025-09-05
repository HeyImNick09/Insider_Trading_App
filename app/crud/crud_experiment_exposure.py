"""
CRUD operations for experiment exposures
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from sqlalchemy import select, update, delete, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.experiment import ExperimentExposure
from app.schemas.experiment import ExperimentExposureCreate
from app.utils.uuid import generate_uuid


class CRUDExperimentExposure:
    """CRUD operations for experiment exposures"""
    
    async def create_or_update(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        variant_id: str,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Tuple[ExperimentExposure, bool]:
        """
        Create a new exposure or update an existing one
        
        Args:
            experiment_id: ID of the experiment
            variant_id: ID of the variant
            user_id: ID of the user (optional)
            session_id: ID of the session (optional)
            context: Additional context about the exposure (optional)
            
        Returns:
            Tuple of (exposure, created) where created is True if a new exposure was created
        """
        # Either user_id or session_id must be provided
        if user_id is None and session_id is None:
            raise ValueError("Either user_id or session_id must be provided")
        
        # Check if exposure already exists
        query = select(ExperimentExposure).where(
            ExperimentExposure.experiment_id == experiment_id,
            ExperimentExposure.variant_id == variant_id
        )
        
        if user_id is not None:
            query = query.where(ExperimentExposure.user_id == user_id)
        else:
            query = query.where(ExperimentExposure.session_id == session_id)
            
        result = await db.execute(query)
        db_obj = result.scalars().first()
        
        if db_obj:
            # Update existing exposure
            db_obj.last_exposure = datetime.utcnow()
            db_obj.exposure_count += 1
            
            # Update context if provided
            if context:
                if db_obj.context:
                    # Merge contexts
                    db_obj.context.update(context)
                else:
                    db_obj.context = context
                    
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            
            return db_obj, False
        else:
            # Create new exposure
            db_obj = ExperimentExposure(
                id=generate_uuid(),
                experiment_id=experiment_id,
                variant_id=variant_id,
                user_id=user_id,
                session_id=session_id,
                context=context,
                first_exposure=datetime.utcnow(),
                last_exposure=datetime.utcnow(),
                exposure_count=1
            )
            
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            
            return db_obj, True
    
    async def get(
        self,
        db: AsyncSession,
        id: str
    ) -> Optional[ExperimentExposure]:
        """
        Get exposure by ID
        """
        query = select(ExperimentExposure).where(ExperimentExposure.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_experiment(
        self,
        db: AsyncSession,
        experiment_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentExposure]:
        """
        Get all exposures for an experiment
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.experiment_id == experiment_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_variant(
        self,
        db: AsyncSession,
        variant_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentExposure]:
        """
        Get all exposures for a variant
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.variant_id == variant_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentExposure]:
        """
        Get all exposures for a user
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.user_id == user_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_session(
        self,
        db: AsyncSession,
        session_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ExperimentExposure]:
        """
        Get all exposures for a session
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.session_id == session_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_user_variant(
        self,
        db: AsyncSession,
        experiment_id: str,
        user_id: int
    ) -> Optional[ExperimentExposure]:
        """
        Get the variant a user is assigned to for an experiment
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.experiment_id == experiment_id,
            ExperimentExposure.user_id == user_id
        )
        
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_session_variant(
        self,
        db: AsyncSession,
        experiment_id: str,
        session_id: str
    ) -> Optional[ExperimentExposure]:
        """
        Get the variant a session is assigned to for an experiment
        """
        query = select(ExperimentExposure).where(
            ExperimentExposure.experiment_id == experiment_id,
            ExperimentExposure.session_id == session_id
        )
        
        result = await db.execute(query)
        return result.scalars().first()
    
    async def count_by_experiment(
        self,
        db: AsyncSession,
        experiment_id: str
    ) -> Dict[str, int]:
        """
        Count exposures by variant for an experiment
        
        Returns:
            Dict mapping variant IDs to exposure counts
        """
        query = select(
            ExperimentExposure.variant_id,
            func.count(ExperimentExposure.id).label("count")
        ).where(
            ExperimentExposure.experiment_id == experiment_id
        ).group_by(
            ExperimentExposure.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: row[1] for row in result}
    
    async def count_unique_users(
        self,
        db: AsyncSession,
        experiment_id: str
    ) -> Dict[str, int]:
        """
        Count unique users by variant for an experiment
        
        Returns:
            Dict mapping variant IDs to user counts
        """
        query = select(
            ExperimentExposure.variant_id,
            func.count(func.distinct(ExperimentExposure.user_id)).label("count")
        ).where(
            ExperimentExposure.experiment_id == experiment_id,
            ExperimentExposure.user_id.isnot(None)
        ).group_by(
            ExperimentExposure.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: row[1] for row in result}
    
    async def count_unique_sessions(
        self,
        db: AsyncSession,
        experiment_id: str
    ) -> Dict[str, int]:
        """
        Count unique sessions by variant for an experiment
        
        Returns:
            Dict mapping variant IDs to session counts
        """
        query = select(
            ExperimentExposure.variant_id,
            func.count(func.distinct(ExperimentExposure.session_id)).label("count")
        ).where(
            ExperimentExposure.experiment_id == experiment_id,
            ExperimentExposure.session_id.isnot(None)
        ).group_by(
            ExperimentExposure.variant_id
        )
        
        result = await db.execute(query)
        return {row[0]: row[1] for row in result}


# Create singleton instance
experiment_exposure = CRUDExperimentExposure()
