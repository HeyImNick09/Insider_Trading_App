"""
CRUD operations for orders
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union

from sqlalchemy import select, update, delete, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.schemas.order import OrderCreate, OrderUpdate
from app.utils.uuid import generate_uuid


class CRUDOrder:
    """CRUD operations for orders"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: OrderCreate,
        user_id: int
    ) -> Order:
        """
        Create a new order
        
        Args:
            db: Database session
            obj_in: Order data
            user_id: ID of the user creating the order
            
        Returns:
            Created order
        """
        db_obj = Order(
            id=generate_uuid(),
            trading_account_id=obj_in.trading_account_id,
            user_id=user_id,
            symbol=obj_in.symbol,
            asset_type=obj_in.asset_type,
            side=obj_in.side,
            type=obj_in.type,
            quantity=obj_in.quantity,
            limit_price=obj_in.limit_price,
            stop_price=obj_in.stop_price,
            status=OrderStatus.PENDING,
            time_in_force=obj_in.time_in_force,
            details=obj_in.details,
            submitted_at=datetime.utcnow(),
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
    ) -> Optional[Order]:
        """
        Get order by ID
        
        Args:
            db: Database session
            id: Order ID
            
        Returns:
            Order or None if not found
        """
        query = select(Order).where(Order.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_external_id(
        self,
        db: AsyncSession,
        external_id: str
    ) -> Optional[Order]:
        """
        Get order by external ID (broker order ID)
        
        Args:
            db: Database session
            external_id: External order ID from broker
            
        Returns:
            Order or None if not found
        """
        query = select(Order).where(Order.external_id == external_id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """
        Get all orders for a user
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of orders
        """
        query = select(Order).where(
            Order.user_id == user_id
        ).order_by(
            desc(Order.submitted_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_account(
        self,
        db: AsyncSession,
        trading_account_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """
        Get all orders for a trading account
        
        Args:
            db: Database session
            trading_account_id: Trading account ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of orders
        """
        query = select(Order).where(
            Order.trading_account_id == trading_account_id
        ).order_by(
            desc(Order.submitted_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_open_orders(
        self,
        db: AsyncSession,
        trading_account_id: str
    ) -> List[Order]:
        """
        Get all open orders for a trading account
        
        Args:
            db: Database session
            trading_account_id: Trading account ID
            
        Returns:
            List of open orders
        """
        query = select(Order).where(
            and_(
                Order.trading_account_id == trading_account_id,
                Order.status.in_(["new", "pending", "partially_filled"])
            )
        ).order_by(
            desc(Order.created_at)
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: Order,
        obj_in: Union[OrderUpdate, Dict[str, Any]]
    ) -> Order:
        """
        Update an order
        
        Args:
            db: Database session
            db_obj: Order to update
            obj_in: New data
            
        Returns:
            Updated order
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
        Delete an order
        
        Args:
            db: Database session
            id: Order ID
            
        Returns:
            True if deleted, False if not found
        """
        query = delete(Order).where(Order.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_status(
        self,
        db: AsyncSession,
        *,
        db_obj: Order,
        status: str,
        filled_quantity: Optional[float] = None,
        average_price: Optional[float] = None
    ) -> Order:
        """
        Update order status
        
        Args:
            db: Database session
            db_obj: Order to update
            status: New status
            filled_quantity: Filled quantity
            average_price: Average fill price
            
        Returns:
            Updated order
        """
        db_obj.status = status
        
        if filled_quantity is not None:
            db_obj.filled_quantity = filled_quantity
            
        if average_price is not None:
            db_obj.average_price = average_price
        
        # Update last_update timestamp
        db_obj.last_update = datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def set_external_id(
        self,
        db: AsyncSession,
        *,
        db_obj: Order,
        external_id: str
    ) -> Order:
        """
        Set external order ID from broker
        
        Args:
            db: Database session
            db_obj: Order to update
            external_id: External order ID from broker
            
        Returns:
            Updated order
        """
        db_obj.external_id = external_id
        db_obj.status = "new"
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj


# Create singleton instance
order = CRUDOrder()
