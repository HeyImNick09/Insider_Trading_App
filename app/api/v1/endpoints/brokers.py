"""
API endpoints for broker connections
"""
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.broker_integration import broker_integration_service, AuthenticationError, ConnectionError
from app.core.security import get_current_active_user
from app.core.security.encryption import encryption_service
from app.crud.crud_broker_connection import broker_connection
from app.crud.crud_trading_account import trading_account
from app.models.broker import BrokerConnectionStatus
from app.models.user import User
from app.schemas.broker import (
    BrokerConnection, BrokerConnectionCreate, BrokerConnectionUpdate,
    TradingAccount, TradingAccountCreate, TradingAccountUpdate
)


router = APIRouter()


@router.post("/connections", response_model=BrokerConnection)
async def create_broker_connection(
    *,
    db: AsyncSession = Depends(deps.get_db),
    connection_in: BrokerConnectionCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new broker connection
    """
    # Create broker connection in database
    # Note: credentials will be automatically encrypted by the EncryptedJSON field
    db_connection = await broker_connection.create(
        db=db,
        obj_in=connection_in,
        user_id=current_user.id
    )
    
    # Try to connect to broker API
    try:
        # Create broker integration
        integration = await broker_integration_service.create_integration(
            broker_connection_id=db_connection.id,
            broker_type=db_connection.broker_type,
            credentials=db_connection.credentials,
            encrypted=True  # Indicate that credentials are encrypted
        )
        
        # Connect to broker API
        await integration.connect()
        
        # Update connection status
        await broker_connection.update_status(
            db=db,
            db_obj=db_connection,
            status=BrokerConnectionStatus.CONNECTED
        )
        
        # Get accounts from broker
        accounts = await integration.get_accounts()
        
        # Create trading accounts in database
        for account in accounts:
            account_in = TradingAccountCreate(
                broker_connection_id=db_connection.id,
                account_number=account["account_number"],
                account_name=account["account_name"],
                account_type=account["account_type"],
                currency=account["currency"],
                is_paper_trading=account["is_paper_trading"],
                is_default=len(accounts) == 1,  # Set as default if only one account
                details=account.get("details")
            )
            
            db_account = await trading_account.create(
                db=db,
                obj_in=account_in,
                user_id=current_user.id
            )
            
            # Update account balances
            if "cash_balance" in account:
                await trading_account.update_balances(
                    db=db,
                    db_obj=db_account,
                    cash_balance=account.get("cash_balance"),
                    equity_value=account.get("equity_value"),
                    total_value=account.get("total_value"),
                    buying_power=account.get("buying_power")
                )
    
    except (AuthenticationError, ConnectionError) as e:
        # Update connection status to error
        await broker_connection.update_status(
            db=db,
            db_obj=db_connection,
            status=BrokerConnectionStatus.ERROR,
            error_message=str(e)
        )
        
        # Remove integration
        await broker_integration_service.remove_integration(db_connection.id)
        
        # Return connection with error
        return db_connection
    
    return db_connection


@router.get("/connections", response_model=List[BrokerConnection])
async def read_broker_connections(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all broker connections for the current user
    """
    connections = await broker_connection.get_by_user(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return connections


@router.get("/connections/{connection_id}", response_model=BrokerConnection)
async def read_broker_connection(
    *,
    db: AsyncSession = Depends(deps.get_db),
    connection_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a broker connection by ID
    """
    db_connection = await broker_connection.get(db=db, id=connection_id)
    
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
    
    return db_connection


@router.put("/connections/{connection_id}", response_model=BrokerConnection)
async def update_broker_connection(
    *,
    db: AsyncSession = Depends(deps.get_db),
    connection_id: str,
    connection_in: BrokerConnectionUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a broker connection
    """
    db_connection = await broker_connection.get(db=db, id=connection_id)
    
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
    
    # Update credentials if provided
    if connection_in.credentials:
        # Remove old integration
        await broker_integration_service.remove_integration(connection_id)
        
        # Update connection
        db_connection = await broker_connection.update(
            db=db,
            db_obj=db_connection,
            obj_in=connection_in
        )
        
        # Try to connect with new credentials
        try:
            # Create broker integration
            integration = await broker_integration_service.create_integration(
                broker_connection_id=db_connection.id,
                broker_type=db_connection.broker_type,
                credentials=db_connection.credentials,
                encrypted=True  # Indicate that credentials are encrypted
            )
            
            # Connect to broker API
            await integration.connect()
            
            # Update connection status
            await broker_connection.update_status(
                db=db,
                db_obj=db_connection,
                status=BrokerConnectionStatus.CONNECTED
            )
        
        except (AuthenticationError, ConnectionError) as e:
            # Update connection status to error
            await broker_connection.update_status(
                db=db,
                db_obj=db_connection,
                status=BrokerConnectionStatus.ERROR,
                error_message=str(e)
            )
    else:
        # Update connection without credentials
        db_connection = await broker_connection.update(
            db=db,
            db_obj=db_connection,
            obj_in=connection_in
        )
    
    return db_connection


@router.delete("/connections/{connection_id}", response_model=bool)
async def delete_broker_connection(
    *,
    db: AsyncSession = Depends(deps.get_db),
    connection_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a broker connection
    """
    db_connection = await broker_connection.get(db=db, id=connection_id)
    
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
    
    # Remove integration
    await broker_integration_service.remove_integration(connection_id)
    
    # Delete connection
    result = await broker_connection.delete(db=db, id=connection_id)
    
    return result


@router.post("/connections/{connection_id}/reconnect", response_model=BrokerConnection)
async def reconnect_broker_connection(
    *,
    db: AsyncSession = Depends(deps.get_db),
    connection_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Reconnect to broker API
    """
    db_connection = await broker_connection.get(db=db, id=connection_id)
    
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
    
    # Try to connect to broker API
    try:
        # Remove old integration if exists
        await broker_integration_service.remove_integration(connection_id)
        
        # Create broker integration
        integration = await broker_integration_service.create_integration(
            broker_connection_id=db_connection.id,
            broker_type=db_connection.broker_type,
            credentials=db_connection.credentials,
            encrypted=True  # Indicate that credentials are encrypted
        )
        
        # Connect to broker API
        await integration.connect()
        
        # Update connection status
        await broker_connection.update_status(
            db=db,
            db_obj=db_connection,
            status=BrokerConnectionStatus.CONNECTED
        )
    
    except (AuthenticationError, ConnectionError) as e:
        # Update connection status to error
        await broker_connection.update_status(
            db=db,
            db_obj=db_connection,
            status=BrokerConnectionStatus.ERROR,
            error_message=str(e)
        )
    
    return db_connection
