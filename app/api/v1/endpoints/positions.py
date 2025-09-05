"""
API endpoints for positions
"""
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.broker_integration import broker_integration_service, ConnectionError
from app.core.security import get_current_active_user
from app.crud.crud_broker_connection import broker_connection
from app.crud.crud_position import position
from app.crud.crud_trading_account import trading_account
from app.models.user import User
from app.schemas.broker import Position, PositionCreate, PositionUpdate


router = APIRouter()


@router.get("", response_model=List[Position])
async def read_positions(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all positions for the current user or for a specific account
    """
    if account_id:
        # Check if account belongs to user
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
        
        # Get positions for account
        positions = await position.get_by_account(
            db=db,
            trading_account_id=account_id,
            skip=skip,
            limit=limit
        )
    else:
        # Get all positions for user
        positions = await position.get_by_user(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
    
    return positions


@router.get("/{position_id}", response_model=Position)
async def read_position(
    *,
    db: AsyncSession = Depends(deps.get_db),
    position_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a position by ID
    """
    db_position = await position.get(db=db, id=position_id)
    
    if not db_position:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Position not found"
        )
    
    if db_position.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return db_position


@router.post("/sync", response_model=List[Position])
async def sync_positions(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Sync positions from broker for a specific account
    """
    # Check if account belongs to user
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
        # Get positions from broker
        broker_positions = await integration.get_positions(db_account.account_number)
        
        # Update or create positions in database
        synced_positions = []
        for pos in broker_positions:
            # Create or update position
            db_position = await position.create_or_update(
                db=db,
                trading_account_id=account_id,
                user_id=current_user.id,
                symbol=pos["symbol"],
                asset_type=pos["asset_type"],
                quantity=pos["quantity"],
                average_entry_price=pos.get("average_entry_price"),
                current_price=pos.get("current_price"),
                market_value=pos.get("market_value"),
                cost_basis=pos.get("cost_basis"),
                details=pos.get("details")
            )
            
            synced_positions.append(db_position)
        
        return synced_positions
    
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to sync positions: {str(e)}"
        )


@router.post("/{position_id}/update-market-data", response_model=Position)
async def update_position_market_data(
    *,
    db: AsyncSession = Depends(deps.get_db),
    position_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update position with current market data
    """
    db_position = await position.get(db=db, id=position_id)
    
    if not db_position:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Position not found"
        )
    
    if db_position.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get trading account
    db_account = await trading_account.get(db=db, id=db_position.trading_account_id)
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trading account not found"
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
        # Get quote from broker
        quote = await integration.get_quote(db_position.symbol)
        
        # Update position with current price
        db_position = await position.update_market_data(
            db=db,
            db_obj=db_position,
            current_price=quote.last_price
        )
        
        return db_position
    
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to update market data: {str(e)}"
        )
