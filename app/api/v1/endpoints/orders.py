"""
API endpoints for orders
"""
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.broker_integration import broker_integration_service, ConnectionError, OrderError
from app.core.security import get_current_active_user
from app.crud.crud_broker_connection import broker_connection
from app.crud.crud_order import order
from app.crud.crud_trading_account import trading_account
from app.models.broker import OrderStatus
from app.models.user import User
from app.schemas.broker import Order, OrderCreate, OrderUpdate


router = APIRouter()


@router.post("", response_model=Order)
async def create_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    order_in: OrderCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new order
    """
    # Check if account belongs to user
    db_account = await trading_account.get(db=db, id=order_in.trading_account_id)
    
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
    
    # Create order in database
    db_order = await order.create(
        db=db,
        obj_in=order_in,
        user_id=current_user.id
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
            # Update order status to error
            await order.update_status(
                db=db,
                db_obj=db_order,
                status=OrderStatus.REJECTED,
            )
            
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to connect to broker: {str(e)}"
            )
    
    try:
        # Place order with broker
        broker_order = await integration.place_order(
            account_id=db_account.account_number,
            symbol=db_order.symbol,
            side=db_order.side,
            order_type=db_order.type,
            quantity=db_order.quantity,
            limit_price=db_order.limit_price,
            stop_price=db_order.stop_price,
            time_in_force=db_order.time_in_force
        )
        
        # Update order with broker order ID and status
        db_order = await order.set_broker_order_id(
            db=db,
            db_obj=db_order,
            broker_order_id=broker_order["broker_order_id"]
        )
        
        # Update order status
        await order.update_status(
            db=db,
            db_obj=db_order,
            status=broker_order["status"],
            filled_quantity=broker_order.get("filled_quantity"),
            average_fill_price=broker_order.get("average_fill_price")
        )
    
    except OrderError as e:
        # Update order status to error
        await order.update_status(
            db=db,
            db_obj=db_order,
            status=OrderStatus.REJECTED,
        )
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to place order: {str(e)}"
        )
    
    return db_order


@router.get("", response_model=List[Order])
async def read_orders(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all orders for the current user or for a specific account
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
        
        # Get orders for account
        orders = await order.get_by_account(
            db=db,
            trading_account_id=account_id,
            skip=skip,
            limit=limit
        )
    else:
        # Get all orders for user
        orders = await order.get_by_user(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
    
    return orders


@router.get("/open", response_model=List[Order])
async def read_open_orders(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all open orders for a specific account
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
    
    # Get open orders for account
    orders = await order.get_open_orders(
        db=db,
        trading_account_id=account_id
    )
    
    return orders


@router.get("/{order_id}", response_model=Order)
async def read_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    order_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get an order by ID
    """
    db_order = await order.get(db=db, id=order_id)
    
    if not db_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if db_order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return db_order


@router.post("/{order_id}/cancel", response_model=Order)
async def cancel_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    order_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Cancel an order
    """
    db_order = await order.get(db=db, id=order_id)
    
    if not db_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if db_order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if order can be canceled
    if db_order.status not in [OrderStatus.PENDING, OrderStatus.OPEN, OrderStatus.PARTIALLY_FILLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order cannot be canceled in status {db_order.status}"
        )
    
    # Get trading account
    db_account = await trading_account.get(db=db, id=db_order.trading_account_id)
    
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
    
    # If order is still pending in our system, just update status
    if db_order.status == OrderStatus.PENDING:
        await order.update_status(
            db=db,
            db_obj=db_order,
            status=OrderStatus.CANCELED
        )
        
        return db_order
    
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
        # Cancel order with broker
        await integration.cancel_order(
            account_id=db_account.account_number,
            order_id=db_order.broker_order_id
        )
        
        # Update order status
        await order.update_status(
            db=db,
            db_obj=db_order,
            status=OrderStatus.CANCELED
        )
    
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to cancel order: {str(e)}"
        )
    
    return db_order


@router.post("/sync", response_model=List[Order])
async def sync_orders(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Sync orders from broker for a specific account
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
        # Get orders from broker
        broker_orders = await integration.get_orders(db_account.account_number)
        
        # Update orders in database
        synced_orders = []
        for broker_order in broker_orders:
            # Check if order exists in database
            db_order = None
            if broker_order.get("broker_order_id"):
                db_order = await order.get_by_broker_order_id(
                    db=db,
                    broker_order_id=broker_order["broker_order_id"]
                )
            
            if db_order:
                # Update existing order
                db_order = await order.update_status(
                    db=db,
                    db_obj=db_order,
                    status=broker_order["status"],
                    filled_quantity=broker_order.get("filled_quantity"),
                    average_fill_price=broker_order.get("average_fill_price")
                )
            else:
                # Create new order
                order_in = OrderCreate(
                    trading_account_id=account_id,
                    symbol=broker_order["symbol"],
                    asset_type=broker_order["asset_type"],
                    side=broker_order["side"],
                    type=broker_order["type"],
                    quantity=broker_order["quantity"],
                    limit_price=broker_order.get("limit_price"),
                    stop_price=broker_order.get("stop_price"),
                    time_in_force=broker_order.get("time_in_force"),
                    details=broker_order.get("details")
                )
                
                db_order = await order.create(
                    db=db,
                    obj_in=order_in,
                    user_id=current_user.id
                )
                
                # Set broker order ID
                db_order = await order.set_broker_order_id(
                    db=db,
                    db_obj=db_order,
                    broker_order_id=broker_order["broker_order_id"]
                )
                
                # Update order status
                db_order = await order.update_status(
                    db=db,
                    db_obj=db_order,
                    status=broker_order["status"],
                    filled_quantity=broker_order.get("filled_quantity"),
                    average_fill_price=broker_order.get("average_fill_price")
                )
            
            synced_orders.append(db_order)
        
        return synced_orders
    
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to sync orders: {str(e)}"
        )
