"""
CRUD operations for experiment variants
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.experiment import ExperimentVariant
from app.schemas.experiment import ExperimentVariantCreate, ExperimentVariantUpdate
from app.utils.uuid import generate_uuid


class CRUDExperimentVariant:
    """CRUD operations for experiment variants"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        obj_in: ExperimentVariantCreate
    ) -> ExperimentVariant:
        """
        Create a new experiment variant
        """
        db_obj = ExperimentVariant(
            id=generate_uuid(),
            experiment_id=experiment_id,
            name=obj_in.name,
            key=obj_in.key,
            description=obj_in.description,
            is_control=obj_in.is_control,
            traffic_allocation=obj_in.traffic_allocation,
            configuration=obj_in.configuration,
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
    ) -> Optional[ExperimentVariant]:
        """
        Get variant by ID
        """
        query = select(ExperimentVariant).where(ExperimentVariant.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_experiment(
        self,
        db: AsyncSession,
        experiment_id: str
    ) -> List[ExperimentVariant]:
        """
        Get all variants for an experiment
        """
        query = select(ExperimentVariant).where(ExperimentVariant.experiment_id == experiment_id)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_key(
        self,
        db: AsyncSession,
        experiment_id: str,
        key: str
    ) -> Optional[ExperimentVariant]:
        """
        Get variant by experiment ID and key
        """
        query = select(ExperimentVariant).where(
            ExperimentVariant.experiment_id == experiment_id,
            ExperimentVariant.key == key
        )
        result = await db.execute(query)
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ExperimentVariant,
        obj_in: ExperimentVariantUpdate
    ) -> ExperimentVariant:
        """
        Update variant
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
        Delete variant
        """
        query = delete(ExperimentVariant).where(ExperimentVariant.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_traffic_allocations(
        self,
        db: AsyncSession,
        *,
        experiment_id: str,
        allocations: Dict[str, float]
    ) -> List[ExperimentVariant]:
        """
        Update traffic allocations for all variants in an experiment
        
        Args:
            experiment_id: ID of the experiment
            allocations: Dict mapping variant IDs to traffic allocations
            
        Returns:
            List of updated variants
        """
        # Get all variants for the experiment
        variants = await self.get_by_experiment(db, experiment_id)
        
        # Check that all variants are in the allocations dict
        variant_ids = {variant.id for variant in variants}
        allocation_ids = set(allocations.keys())
        
        if variant_ids != allocation_ids:
            missing_ids = variant_ids - allocation_ids
            extra_ids = allocation_ids - variant_ids
            
            error_msg = []
            if missing_ids:
                error_msg.append(f"Missing allocations for variants: {', '.join(missing_ids)}")
            if extra_ids:
                error_msg.append(f"Extra allocations for non-existent variants: {', '.join(extra_ids)}")
                
            raise ValueError(", ".join(error_msg))
        
        # Check that allocations sum to 100%
        total_allocation = sum(allocations.values())
        if abs(total_allocation - 100.0) > 0.01:  # Allow small floating point errors
            raise ValueError(f"Traffic allocations must sum to 100% (got {total_allocation}%)")
        
        # Update each variant
        updated_variants = []
        for variant in variants:
            variant.traffic_allocation = allocations[variant.id]
            variant.updated_at = datetime.utcnow()
            db.add(variant)
            updated_variants.append(variant)
            
        await db.commit()
        
        # Refresh all variants
        for variant in updated_variants:
            await db.refresh(variant)
            
        return updated_variants


# Create singleton instance
experiment_variant = CRUDExperimentVariant()
