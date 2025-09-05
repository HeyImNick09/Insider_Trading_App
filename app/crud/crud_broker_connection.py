"""
CRUD operations for broker connections
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union

from sqlalchemy import select, update, delete, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.broker import BrokerConnection, BrokerConnectionStatus, BrokerType
from app.schemas.broker import BrokerConnectionCreate, BrokerConnectionUpdate
from app.utils.uuid import generate_uuid


class CRUDBrokerConnection:
    """CRUD operations for broker connections"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: BrokerConnectionCreate,
        user_id: int
    ) -> BrokerConnection:
        """
        Create a new broker connection
        
        Args:
            db: Database session
            obj_in: Broker connection data
            user_id: ID of the user creating the connection
            
        Returns:
            Created broker connection
        """
        db_obj = BrokerConnection(
            id=generate_uuid(),
            user_id=user_id,
            broker_type=obj_in.broker_type,
            name=obj_in.name,
            description=obj_in.description,
            credentials=obj_in.credentials,
            status=BrokerConnectionStatus.PENDING,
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
    ) -> Optional[BrokerConnection]:
        """
        Get broker connection by ID
        
        Args:
            db: Database session
            id: Broker connection ID
            
        Returns:
            Broker connection or None if not found
        """
        query = select(BrokerConnection).where(BrokerConnection.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[BrokerConnection]:
        """
        Get all broker connections for a user
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of broker connections
        """
        query = select(BrokerConnection).where(
            BrokerConnection.user_id == user_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_type(
        self,
        db: AsyncSession,
        user_id: int,
        broker_type: BrokerType
    ) -> List[BrokerConnection]:
        """
        Get all broker connections for a user by broker type
        
        Args:
            db: Database session
            user_id: User ID
            broker_type: Broker type
            
        Returns:
            List of broker connections
        """
        query = select(BrokerConnection).where(
            and_(
                BrokerConnection.user_id == user_id,
                BrokerConnection.broker_type == broker_type
            )
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: BrokerConnection,
        obj_in: Union[BrokerConnectionUpdate, Dict[str, Any]]
    ) -> BrokerConnection:
        """
        Update a broker connection
        
        Args:
            db: Database session
            db_obj: Broker connection to update
            obj_in: New data
            
        Returns:
            Updated broker connection
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        # Update fields
        for field in update_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        # Always update the updated_at timestamp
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
        Delete a broker connection
        
        Args:
            db: Database session
            id: Broker connection ID
            
        Returns:
            True if deleted, False if not found
        """
        query = delete(BrokerConnection).where(BrokerConnection.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_status(
        self,
        db: AsyncSession,
        *,
        db_obj: BrokerConnection,
        status: BrokerConnectionStatus,
        error_message: Optional[str] = None
    ) -> BrokerConnection:
        """
        Update broker connection status
        
        Args:
            db: Database session
            db_obj: Broker connection to update
            status: New status
            error_message: Error message (if status is ERROR)
            
        Returns:
            Updated broker connection
        """
        db_obj.status = status
        
        if status == BrokerConnectionStatus.CONNECTED:
            db_obj.last_connected_at = datetime.utcnow()
            db_obj.error_message = None
        elif status == BrokerConnectionStatus.ERROR:
            db_obj.error_message = error_message
        
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj


# Create singleton instance
broker_connection = CRUDBrokerConnection()
