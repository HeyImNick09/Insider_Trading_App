"""
API endpoints for trading accounts
"""
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.broker_integration import broker_integration_service, ConnectionError
from app.core.security import get_current_active_user
from app.crud.crud_broker_connection import broker_connection
from app.crud.crud_trading_account import trading_account
from app.models.user import User
from app.schemas.broker import TradingAccount, TradingAccountCreate, TradingAccountUpdate


router = APIRouter()


@router.post("", response_model=TradingAccount)
async def create_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_in: TradingAccountCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new trading account
    """
    # Check if broker connection exists and belongs to user
    db_connection = await broker_connection.get(db=db, id=account_in.broker_connection_id)
    
    if not db_connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Broker connection not found"
        )
    
    if db_connection.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create trading account
    db_account = await trading_account.create(
        db=db,
        obj_in=account_in,
        user_id=current_user.id
    )
    
    return db_account


@router.get("", response_model=List[TradingAccount])
async def read_trading_accounts(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all trading accounts for the current user
    """
    accounts = await trading_account.get_by_user(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return accounts


@router.get("/default", response_model=TradingAccount)
async def read_default_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get the default trading account for the current user
    """
    db_account = await trading_account.get_default_account(
        db=db,
        user_id=current_user.id
    )
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Default trading account not found"
        )
    
    return db_account


@router.get("/{account_id}", response_model=TradingAccount)
async def read_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a trading account by ID
    """
    db_account = await trading_account.get(db=db, id=account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
        )
    
    if db_account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return db_account


@router.put("/{account_id}", response_model=TradingAccount)
async def update_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    account_in: TradingAccountUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a trading account
    """
    db_account = await trading_account.get(db=db, id=account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
        )
    
    if db_account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db_account = await trading_account.update(
        db=db,
        db_obj=db_account,
        obj_in=account_in
    )
    
    return db_account


@router.delete("/{account_id}", response_model=bool)
async def delete_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a trading account
    """
    db_account = await trading_account.get(db=db, id=account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
        )
    
    if db_account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    result = await trading_account.delete(db=db, id=account_id)
    
    return result


@router.post("/{account_id}/sync", response_model=TradingAccount)
async def sync_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Sync trading account balances from broker
    """
    db_account = await trading_account.get(db=db, id=account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
        )
    
    if db_account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get broker connection
    db_connection = await broker_connection.get(db=db, id=db_account.broker_connection_id)
    
    if not db_connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Broker connection not found"
        )
    
    # Get broker integration
    integration = broker_integration_service.get_integration(db_connection.id)
    
    if not integration:
        # Create integration if not exists
        try:
            integration = await broker_integration_service.create_integration(
                broker_connection_id=db_connection.id,
                broker_type=db_connection.broker_type,
                credentials=db_connection.credentials
            )
            
            # Connect to broker API
            await integration.connect()
        
        except ConnectionError as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to connect to broker: {str(e)}"
            )
    
    try:
        # Get account balances
        balances = await integration.get_account_balances(db_account.account_number)
        
        # Update account balances
        db_account = await trading_account.update_balances(
            db=db,
            db_obj=db_account,
            cash_balance=balances.get("cash_balance"),
            equity_value=balances.get("equity_value"),
            total_value=balances.get("total_value"),
            buying_power=balances.get("buying_power")
        )
    
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to sync account: {str(e)}"
        )
    
    return db_account


@router.post("/{account_id}/set-default", response_model=TradingAccount)
async def set_default_trading_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Set a trading account as default
    """
    db_account = await trading_account.get(db=db, id=account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
        )
    
    if db_account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Update account
    db_account = await trading_account.update(
        db=db,
        db_obj=db_account,
        obj_in={"is_default": True}
    )
    
    return db_account
