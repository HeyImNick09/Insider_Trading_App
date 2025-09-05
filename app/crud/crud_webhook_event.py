"""
CRUD operations for webhook events
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.webhook import WebhookEvent
from app.models.broker import BrokerType
from app.schemas.webhook import WebhookEventCreate, WebhookEventUpdate


class CRUDWebhookEvent(CRUDBase[WebhookEvent, WebhookEventCreate, WebhookEventUpdate]):
    """
    CRUD operations for webhook events
    """
    
    async def get_by_broker_type(
        self,
        db: AsyncSession,
        *,
        broker_type: BrokerType,
        skip: int = 0,
        limit: int = 100
    ) -> List[WebhookEvent]:
        """
        Get webhook events by broker type
        """
        query = (
            select(self.model)
            .where(self.model.broker_type == broker_type)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_event_type(
        self,
        db: AsyncSession,
        *,
        event_type: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[WebhookEvent]:
        """
        Get webhook events by event type
        """
        query = (
            select(self.model)
            .where(self.model.event_type == event_type)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_unprocessed(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[WebhookEvent]:
        """
        Get unprocessed webhook events
        """
        query = (
            select(self.model)
            .where(self.model.processed == False)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.asc())
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def mark_as_processed(
        self,
        db: AsyncSession,
        *,
        id: UUID,
        error: Optional[str] = None
    ) -> WebhookEvent:
        """
        Mark webhook event as processed
        """
        db_obj = await self.get(db=db, id=id)
        if not db_obj:
            return None
        
        update_data = {
            "processed": True,
            "processed_at": datetime.utcnow()
        }
        
        if error:
            update_data["processing_error"] = error
        
        db_obj = await self.update(
            db=db,
            db_obj=db_obj,
            obj_in=update_data
        )
        
        return db_obj


webhook_event = CRUDWebhookEvent(WebhookEvent)
