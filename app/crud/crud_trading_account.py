"""
CRUD operations for trading accounts
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union

from sqlalchemy import select, update, delete, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.broker import TradingAccount, AccountStatus
from app.schemas.broker import TradingAccountCreate, TradingAccountUpdate
from app.utils.uuid import generate_uuid


class CRUDTradingAccount:
    """CRUD operations for trading accounts"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: TradingAccountCreate,
        user_id: int
    ) -> TradingAccount:
        """
        Create a new trading account
        
        Args:
            db: Database session
            obj_in: Trading account data
            user_id: ID of the user creating the account
            
        Returns:
            Created trading account
        """
        db_obj = TradingAccount(
            id=generate_uuid(),
            broker_connection_id=obj_in.broker_connection_id,
            user_id=user_id,
            account_number=obj_in.account_number,
            account_name=obj_in.account_name,
            account_type=obj_in.account_type,
            status=AccountStatus.ACTIVE,
            currency=obj_in.currency,
            is_default=obj_in.is_default,
            is_paper_trading=obj_in.is_paper_trading,
            details=obj_in.details,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # If this is the default account, unset default flag on other accounts
        if obj_in.is_default:
            await self._unset_default_accounts(db, user_id, exclude_id=None)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get(
        self,
        db: AsyncSession,
        id: str
    ) -> Optional[TradingAccount]:
        """
        Get trading account by ID
        
        Args:
            db: Database session
            id: Trading account ID
            
        Returns:
            Trading account or None if not found
        """
        query = select(TradingAccount).where(TradingAccount.id == id)
        result = await db.execute(query)
        return result.scalars().first()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[TradingAccount]:
        """
        Get all trading accounts for a user
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of trading accounts
        """
        query = select(TradingAccount).where(
            TradingAccount.user_id == user_id
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_by_broker_connection(
        self,
        db: AsyncSession,
        broker_connection_id: str
    ) -> List[TradingAccount]:
        """
        Get all trading accounts for a broker connection
        
        Args:
            db: Database session
            broker_connection_id: Broker connection ID
            
        Returns:
            List of trading accounts
        """
        query = select(TradingAccount).where(
            TradingAccount.broker_connection_id == broker_connection_id
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_default_account(
        self,
        db: AsyncSession,
        user_id: int
    ) -> Optional[TradingAccount]:
        """
        Get the default trading account for a user
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Default trading account or None if not found
        """
        query = select(TradingAccount).where(
            and_(
                TradingAccount.user_id == user_id,
                TradingAccount.is_default == True,
                TradingAccount.status == AccountStatus.ACTIVE
            )
        )
        
        result = await db.execute(query)
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: TradingAccount,
        obj_in: Union[TradingAccountUpdate, Dict[str, Any]]
    ) -> TradingAccount:
        """
        Update a trading account
        
        Args:
            db: Database session
            db_obj: Trading account to update
            obj_in: New data
            
        Returns:
            Updated trading account
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        # Handle default account flag
        if "is_default" in update_data and update_data["is_default"]:
            await self._unset_default_accounts(db, db_obj.user_id, exclude_id=db_obj.id)
        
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
        Delete a trading account
        
        Args:
            db: Database session
            id: Trading account ID
            
        Returns:
            True if deleted, False if not found
        """
        query = delete(TradingAccount).where(TradingAccount.id == id)
        result = await db.execute(query)
        await db.commit()
        
        return result.rowcount > 0
    
    async def update_balances(
        self,
        db: AsyncSession,
        *,
        db_obj: TradingAccount,
        cash_balance: Optional[float] = None,
        equity_value: Optional[float] = None,
        total_value: Optional[float] = None,
        buying_power: Optional[float] = None
    ) -> TradingAccount:
        """
        Update trading account balances
        
        Args:
            db: Database session
            db_obj: Trading account to update
            cash_balance: Cash balance
            equity_value: Equity value
            total_value: Total account value
            buying_power: Buying power
            
        Returns:
            Updated trading account
        """
        if cash_balance is not None:
            db_obj.cash_balance = cash_balance
        
        if equity_value is not None:
            db_obj.equity_value = equity_value
        
        if total_value is not None:
            db_obj.total_value = total_value
        
        if buying_power is not None:
            db_obj.buying_power = buying_power
        
        db_obj.last_synced_at = datetime.utcnow()
        db_obj.updated_at = datetime.utcnow()
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def _unset_default_accounts(
        self,
        db: AsyncSession,
        user_id: int,
        exclude_id: Optional[str]
    ) -> None:
        """
        Unset default flag on all accounts except the specified one
        
        Args:
            db: Database session
            user_id: User ID
            exclude_id: ID of account to exclude
        """
        query = update(TradingAccount).where(
            and_(
                TradingAccount.user_id == user_id,
                TradingAccount.is_default == True,
                TradingAccount.id != exclude_id if exclude_id else True
            )
        ).values(is_default=False)
        
        await db.execute(query)


# Create singleton instance
trading_account = CRUDTradingAccount()
