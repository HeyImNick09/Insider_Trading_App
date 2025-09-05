"""
A/B Testing service for experiment assignment and tracking
"""
import hashlib
import random
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple, Union

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.experiment import Experiment, ExperimentStatus, ExperimentVariant
from app.models.user import User
from app.crud.crud_experiment import experiment
from app.crud.crud_experiment_variant import experiment_variant
from app.crud.crud_experiment_exposure import experiment_exposure
from app.crud.crud_experiment_event import experiment_event
from app.schemas.experiment import ExperimentAssignment


class ABTestingService:
    """
    A/B Testing service for experiment assignment and tracking
    """
    
    def __init__(self):
        """Initialize the A/B testing service"""
        self._cache = {}  # Simple in-memory cache for experiment data
        self._cache_ttl = 60  # Cache TTL in seconds
        self._cache_last_updated = {}  # Last updated timestamp for cache entries
    
    async def _get_experiment(
        self,
        db: AsyncSession,
        experiment_key: str
    ) -> Optional[Experiment]:
        """
        Get experiment by key with caching
        """
        # Check cache
        now = datetime.utcnow().timestamp()
        cache_key = f"experiment:{experiment_key}"
        
        if (
            cache_key in self._cache and
            cache_key in self._cache_last_updated and
            now - self._cache_last_updated[cache_key] < self._cache_ttl
        ):
            return self._cache[cache_key]
        
        # Get from database
        db_obj = await experiment.get_by_key(db, key=experiment_key)
        
        # Update cache
        if db_obj:
            self._cache[cache_key] = db_obj
            self._cache_last_updated[cache_key] = now
            
        return db_obj
    
    def _get_variant_for_user(
        self,
        experiment: Experiment,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        sticky: bool = True
    ) -> ExperimentVariant:
        """
        Deterministically assign a variant to a user or session
        
        Args:
            experiment: Experiment to assign variant for
            user_id: User ID (optional)
            session_id: Session ID (optional)
            sticky: Whether to use deterministic assignment (default: True)
            
        Returns:
            Assigned variant
        """
        # Either user_id or session_id must be provided
        if user_id is None and session_id is None:
            raise ValueError("Either user_id or session_id must be provided")
        
        # Get variants
        variants = experiment.variants
        if not variants:
            raise ValueError(f"Experiment {experiment.key} has no variants")
        
        # If not sticky, randomly assign variant based on traffic allocation
        if not sticky:
            # Generate random number between 0 and 100
            rand = random.random() * 100
            
            # Assign variant based on traffic allocation
            cumulative = 0
            for variant in variants:
                cumulative += variant.traffic_allocation
                if rand <= cumulative:
                    return variant
                    
            # Fallback to last variant
            return variants[-1]
        
        # Deterministic assignment based on user_id or session_id
        # This ensures the same user always gets the same variant
        
        # Create a hash of the experiment key and user/session ID
        hash_input = f"{experiment.key}:{user_id or ''}:{session_id or ''}"
        hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
        
        # Normalize hash to a value between 0 and 100
        normalized_hash = hash_value % 100
        
        # Assign variant based on traffic allocation
        cumulative = 0
        for variant in variants:
            cumulative += variant.traffic_allocation
            if normalized_hash < cumulative:
                return variant
                
        # Fallback to last variant
        return variants[-1]
    
    async def get_assignment(
        self,
        db: AsyncSession,
        experiment_key: str,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        sticky: bool = True,
        record_exposure: bool = True
    ) -> Optional[ExperimentAssignment]:
        """
        Get experiment assignment for a user or session
        
        Args:
            db: Database session
            experiment_key: Experiment key
            user_id: User ID (optional)
            session_id: Session ID (optional)
            context: Additional context about the exposure (optional)
            sticky: Whether to use deterministic assignment (default: True)
            record_exposure: Whether to record the exposure (default: True)
            
        Returns:
            Experiment assignment or None if experiment is not running
        """
        # Either user_id or session_id must be provided
        if user_id is None and session_id is None:
            raise ValueError("Either user_id or session_id must be provided")
        
        # Get experiment
        db_experiment = await self._get_experiment(db, experiment_key)
        if not db_experiment:
            return None
            
        # Check if experiment is running
        if db_experiment.status != ExperimentStatus.RUNNING:
            return None
            
        # Check if user is in sample
        if db_experiment.sample_size is not None and db_experiment.sample_size < 100:
            # Create a hash of the experiment key and user/session ID
            hash_input = f"{experiment_key}:{user_id or ''}:{session_id or ''}"
            hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
            
            # Normalize hash to a value between 0 and 100
            normalized_hash = hash_value % 100
            
            # Check if user is in sample
            if normalized_hash >= db_experiment.sample_size:
                return None
        
        # Check if user has existing assignment
        if user_id:
            exposure = await experiment_exposure.get_user_variant(db, db_experiment.id, user_id)
            if exposure:
                # Get variant
                for variant in db_experiment.variants:
                    if variant.id == exposure.variant_id:
                        # Record exposure if requested
                        if record_exposure:
                            await experiment_exposure.create_or_update(
                                db,
                                experiment_id=db_experiment.id,
                                variant_id=variant.id,
                                user_id=user_id,
                                session_id=session_id,
                                context=context
                            )
                        
                        # Return assignment
                        return ExperimentAssignment(
                            experiment_id=db_experiment.id,
                            experiment_key=db_experiment.key,
                            variant_id=variant.id,
                            variant_key=variant.key,
                            is_control=variant.is_control,
                            configuration=variant.configuration
                        )
        elif session_id:
            exposure = await experiment_exposure.get_session_variant(db, db_experiment.id, session_id)
            if exposure:
                # Get variant
                for variant in db_experiment.variants:
                    if variant.id == exposure.variant_id:
                        # Record exposure if requested
                        if record_exposure:
                            await experiment_exposure.create_or_update(
                                db,
                                experiment_id=db_experiment.id,
                                variant_id=variant.id,
                                user_id=user_id,
                                session_id=session_id,
                                context=context
                            )
                        
                        # Return assignment
                        return ExperimentAssignment(
                            experiment_id=db_experiment.id,
                            experiment_key=db_experiment.key,
                            variant_id=variant.id,
                            variant_key=variant.key,
                            is_control=variant.is_control,
                            configuration=variant.configuration
                        )
        
        # Assign variant
        variant = self._get_variant_for_user(db_experiment, user_id, session_id, sticky)
        
        # Record exposure if requested
        if record_exposure:
            await experiment_exposure.create_or_update(
                db,
                experiment_id=db_experiment.id,
                variant_id=variant.id,
                user_id=user_id,
                session_id=session_id,
                context=context
            )
        
        # Return assignment
        return ExperimentAssignment(
            experiment_id=db_experiment.id,
            experiment_key=db_experiment.key,
            variant_id=variant.id,
            variant_key=variant.key,
            is_control=variant.is_control,
            configuration=variant.configuration
        )
    
    async def track_event(
        self,
        db: AsyncSession,
        experiment_key: str,
        event_name: str,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        event_value: Optional[float] = None,
        event_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Track an event for an experiment
        
        Args:
            db: Database session
            experiment_key: Experiment key
            event_name: Event name
            user_id: User ID (optional)
            session_id: Session ID (optional)
            event_value: Value associated with the event (optional)
            event_data: Additional data about the event (optional)
            
        Returns:
            True if event was tracked, False otherwise
        """
        # Either user_id or session_id must be provided
        if user_id is None and session_id is None:
            raise ValueError("Either user_id or session_id must be provided")
        
        # Get experiment
        db_experiment = await self._get_experiment(db, experiment_key)
        if not db_experiment:
            return False
            
        # Check if experiment is running
        if db_experiment.status != ExperimentStatus.RUNNING:
            return False
        
        # Get variant assignment
        variant_id = None
        if user_id:
            exposure = await experiment_exposure.get_user_variant(db, db_experiment.id, user_id)
            if exposure:
                variant_id = exposure.variant_id
        elif session_id:
            exposure = await experiment_exposure.get_session_variant(db, db_experiment.id, session_id)
            if exposure:
                variant_id = exposure.variant_id
        
        # Track event
        await experiment_event.create(
            db,
            experiment_id=db_experiment.id,
            event_name=event_name,
            variant_id=variant_id,
            user_id=user_id,
            session_id=session_id,
            event_value=event_value,
            event_data=event_data
        )
        
        return True


# Create singleton instance
ab_testing = ABTestingService()
