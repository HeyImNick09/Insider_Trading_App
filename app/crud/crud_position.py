"""
CRUD operations for positions
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union

from sqlalchemy import select, update, delete, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.broker import Position, AssetType
from app.schemas.broker import PositionCreate, PositionUpdate
from app.utils.uuid import generate_uuid


class CRUDPosition:
    """CRUD operations for positions"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: PositionCreate,
        user_id: int
    ) -> Position:
        """
        Create a new position
        
        Args:
            db: Database session
            obj_in: Position data
            user_id: ID of the user creating the position
            
        Returns:
            Created position
        """
        db_obj = Position(
            id=generate_uuid(),
            trading_account_id=obj_in.trading_account_id,
            user_id=user_id,
            symbol=obj_in.symbol,
            asset_type=obj_in.asset_type,
            quantity=obj_in.quantity,
            average_entry_price=obj_in.average_entry_price,
            current_price=obj_in.current_price,
            market_value=obj_in.market_value,
            cost_basis=obj_in.cost_basis,
            unrealized_pl=obj_in.unrealized_pl,
            unrealized_pl_percent=obj_in.unrealized_pl_percent,
            details=obj_in.details,
            last_updated_at=datetime.utcnow(),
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
    ) -> Optional[Position]:
        """
        Get position by ID
        
        Args:
            db: Database session
            id: Position ID
            
        Returns:
            Position or None if not found
        """
        query = select(Position).where(Position.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Position]:
        """
        Get all positions for a user
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of positions
        """
        query = select(Position).where(
            Position.user_id == user_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_account(
        self,
        db: AsyncSession,
        trading_account_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Position]:
        """
        Get all positions for a trading account
        
        Args:
            db: Database session
            trading_account_id: Trading account ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of positions
        """
        query = select(Position).where(
            Position.trading_account_id == trading_account_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_symbol(
        self,
        db: AsyncSession,
        trading_account_id: str,
        symbol: str
    ) -> Optional[Position]:
        """
        Get position by symbol for a trading account
        
        Args:
            db: Database session
            trading_account_id: Trading account ID
            symbol: Symbol
            
        Returns:
            Position or None if not found
        """
        query = select(Position).where(
            and_(
                Position.trading_account_id == trading_account_id,
                Position.symbol == symbol
            )
        )
        
        result = await db.execute(query)
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: Position,
        obj_in: Union[PositionUpdate, Dict[str, Any]]
    ) -> Position:
        """
        Update a position
        
        Args:
            db: Database session
            db_obj: Position to update
            obj_in: New data
            
        Returns:
            Updated position
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        # Update fields
        for field in update_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        # Always update the timestamps
        db_obj.last_updated_at = datetime.utcnow()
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
        Delete a position
        
        Args:
            db: Database session
            id: Position ID
            
        Returns:
            True if deleted, False if not found
        """
        query = delete(Position).where(Position.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_market_data(
        self,
        db: AsyncSession,
        *,
        db_obj: Position,
        current_price: float
    ) -> Position:
        """
        Update position with current market data
        
        Args:
            db: Database session
            db_obj: Position to update
            current_price: Current market price
            
        Returns:
            Updated position
        """
        # Update price
        db_obj.current_price = current_price
        
        # Calculate market value
        db_obj.market_value = db_obj.quantity * current_price
        
        # Calculate unrealized P&L if we have cost basis
        if db_obj.cost_basis and db_obj.cost_basis > 0:
            db_obj.unrealized_pl = db_obj.market_value - db_obj.cost_basis
            db_obj.unrealized_pl_percent = (db_obj.unrealized_pl / db_obj.cost_basis) * 100
        
        # Update timestamps
        db_obj.last_updated_at = datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def create_or_update(
        self,
        db: AsyncSession,
        *,
        trading_account_id: str,
        user_id: int,
        symbol: str,
        asset_type: AssetType,
        quantity: float,
        average_entry_price: Optional[float] = None,
        current_price: Optional[float] = None,
        market_value: Optional[float] = None,
        cost_basis: Optional[float] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> Position:
        """
        Create or update a position
        
        Args:
            db: Database session
            trading_account_id: Trading account ID
            user_id: User ID
            symbol: Symbol
            asset_type: Asset type
            quantity: Quantity
            average_entry_price: Average entry price
            current_price: Current price
            market_value: Market value
            cost_basis: Cost basis
            details: Additional details
            
        Returns:
            Created or updated position
        """
        # Check if position exists
        position = await self.get_by_symbol(db, trading_account_id, symbol)
        
        if position:
            # Update existing position
            update_data = {
                "quantity": quantity
            }
            
            if average_entry_price is not None:
                update_data["average_entry_price"] = average_entry_price
                
            if current_price is not None:
                update_data["current_price"] = current_price
                
            if market_value is not None:
                update_data["market_value"] = market_value
                
            if cost_basis is not None:
                update_data["cost_basis"] = cost_basis
                
            if details is not None:
                update_data["details"] = details
            
            # Calculate unrealized P&L
            if current_price is not None and cost_basis is not None and cost_basis > 0:
                market_value = quantity * current_price
                unrealized_pl = market_value - cost_basis
                unrealized_pl_percent = (unrealized_pl / cost_basis) * 100
                
                update_data["market_value"] = market_value
                update_data["unrealized_pl"] = unrealized_pl
                update_data["unrealized_pl_percent"] = unrealized_pl_percent
            
            return await self.update(db, db_obj=position, obj_in=update_data)
        else:
            # Create new position
            position_data = PositionCreate(
                trading_account_id=trading_account_id,
                symbol=symbol,
                asset_type=asset_type,
                quantity=quantity,
                average_entry_price=average_entry_price,
                current_price=current_price,
                market_value=market_value,
                cost_basis=cost_basis,
                details=details
            )
            
            # Calculate unrealized P&L
            if current_price is not None and cost_basis is not None and cost_basis > 0:
                market_value = quantity * current_price
                unrealized_pl = market_value - cost_basis
                unrealized_pl_percent = (unrealized_pl / cost_basis) * 100
                
                position_data.market_value = market_value
                position_data.unrealized_pl = unrealized_pl
                position_data.unrealized_pl_percent = unrealized_pl_percent
            
            return await self.create(db, obj_in=position_data, user_id=user_id)


# Create singleton instance
position = CRUDPosition()
