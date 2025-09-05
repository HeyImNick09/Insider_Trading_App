"""
API endpoints for market data
"""
import uuid
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.market_data_service import market_data_service, MarketDataError
from app.core.security import get_current_active_user
from app.crud.crud_market_data import (
    market_data_source, market_data_subscription, quote, trade, bar
)
from app.models.user import User
from app.schemas.market_data import (
    MarketDataSource, MarketDataSourceCreate, MarketDataSourceUpdate,
    MarketDataSubscription, MarketDataSubscriptionCreate, MarketDataSubscriptionUpdate,
    Quote, Trade, Bar, QuoteList, TradeList, BarList
)


router = APIRouter()


# Market Data Sources
@router.post("/sources", response_model=MarketDataSource)
async def create_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_in: MarketDataSourceCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new market data source
    """
    # Check if user is superuser
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create market data source
    db_source = await market_data_source.create(db=db, obj_in=source_in)
    
    return db_source


@router.get("/sources", response_model=List[MarketDataSource])
async def read_market_data_sources(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all market data sources
    """
    sources = await market_data_source.get_multi(db=db, skip=skip, limit=limit)
    return sources


@router.get("/sources/{source_id}", response_model=MarketDataSource)
async def read_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a market data source by ID
    """
    db_source = await market_data_source.get(db=db, id=source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    return db_source


@router.put("/sources/{source_id}", response_model=MarketDataSource)
async def update_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_id: str,
    source_in: MarketDataSourceUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a market data source
    """
    # Check if user is superuser
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db_source = await market_data_source.get(db=db, id=source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    # Update market data source
    db_source = await market_data_source.update(
        db=db,
        db_obj=db_source,
        obj_in=source_in
    )
    
    # If source is active, update provider
    if db_source.status == "active":
        await market_data_service.remove_provider(source_id)
        await market_data_service.add_provider(db_source)
    
    return db_source


@router.delete("/sources/{source_id}", response_model=bool)
async def delete_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a market data source
    """
    # Check if user is superuser
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db_source = await market_data_source.get(db=db, id=source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    # Remove provider if active
    await market_data_service.remove_provider(source_id)
    
    # Delete market data source
    result = await market_data_source.delete(db=db, id=source_id)
    
    return result


@router.post("/sources/{source_id}/connect", response_model=MarketDataSource)
async def connect_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Connect to a market data source
    """
    # Check if user is superuser
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db_source = await market_data_source.get(db=db, id=source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    try:
        # Add provider
        provider = await market_data_service.add_provider(db_source)
        
        # Connect provider
        result = await market_data_service.connect_provider(source_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to connect to market data source"
            )
        
        # Refresh source from database
        db_source = await market_data_source.get(db=db, id=source_id)
        
        return db_source
    except MarketDataError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/sources/{source_id}/disconnect", response_model=MarketDataSource)
async def disconnect_market_data_source(
    *,
    db: AsyncSession = Depends(deps.get_db),
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Disconnect from a market data source
    """
    # Check if user is superuser
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db_source = await market_data_source.get(db=db, id=source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    try:
        # Disconnect provider
        result = await market_data_service.disconnect_provider(source_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to disconnect from market data source"
            )
        
        # Remove provider
        await market_data_service.remove_provider(source_id)
        
        # Refresh source from database
        db_source = await market_data_source.get(db=db, id=source_id)
        
        return db_source
    except MarketDataError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# Market Data Subscriptions
@router.post("/subscriptions", response_model=MarketDataSubscription)
async def create_market_data_subscription(
    *,
    db: AsyncSession = Depends(deps.get_db),
    subscription_in: MarketDataSubscriptionCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new market data subscription
    """
    # Check if market data source exists
    db_source = await market_data_source.get(db=db, id=subscription_in.data_source_id)
    
    if not db_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data source not found"
        )
    
    # Create market data subscription
    db_subscription = await market_data_subscription.create(
        db=db,
        obj_in=subscription_in,
        user_id=current_user.id
    )
    
    # Subscribe to market data if source is active
    if db_source.status == "active":
        try:
            await market_data_service.subscribe(
                source_id=db_subscription.data_source_id,
                symbol=db_subscription.symbol,
                data_type=db_subscription.data_type,
                frequency=db_subscription.frequency,
                client_id=str(current_user.id)
            )
        except MarketDataError as e:
            # Log error but don't fail the request
            pass
    
    return db_subscription


@router.get("/subscriptions", response_model=List[MarketDataSubscription])
async def read_market_data_subscriptions(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all market data subscriptions for the current user
    """
    subscriptions, _ = await market_data_subscription.get_by_user(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return subscriptions


@router.get("/subscriptions/{subscription_id}", response_model=MarketDataSubscription)
async def read_market_data_subscription(
    *,
    db: AsyncSession = Depends(deps.get_db),
    subscription_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a market data subscription by ID
    """
    db_subscription = await market_data_subscription.get(db=db, id=subscription_id)
    
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data subscription not found"
        )
    
    # Check if user owns the subscription
    if db_subscription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return db_subscription


@router.put("/subscriptions/{subscription_id}", response_model=MarketDataSubscription)
async def update_market_data_subscription(
    *,
    db: AsyncSession = Depends(deps.get_db),
    subscription_id: str,
    subscription_in: MarketDataSubscriptionUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a market data subscription
    """
    db_subscription = await market_data_subscription.get(db=db, id=subscription_id)
    
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data subscription not found"
        )
    
    # Check if user owns the subscription
    if db_subscription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Update market data subscription
    db_subscription = await market_data_subscription.update(
        db=db,
        db_obj=db_subscription,
        obj_in=subscription_in
    )
    
    # Update subscription if data type or frequency changed
    if subscription_in.data_type or subscription_in.frequency:
        # Get market data source
        db_source = await market_data_source.get(db=db, id=db_subscription.data_source_id)
        
        if db_source and db_source.status == "active":
            try:
                # Unsubscribe from old data type/frequency
                await market_data_service.unsubscribe(
                    source_id=db_subscription.data_source_id,
                    symbol=db_subscription.symbol,
                    data_type=db_subscription.data_type,
                    frequency=db_subscription.frequency,
                    client_id=str(current_user.id)
                )
                
                # Subscribe to new data type/frequency
                await market_data_service.subscribe(
                    source_id=db_subscription.data_source_id,
                    symbol=db_subscription.symbol,
                    data_type=subscription_in.data_type or db_subscription.data_type,
                    frequency=subscription_in.frequency or db_subscription.frequency,
                    client_id=str(current_user.id)
                )
            except MarketDataError as e:
                # Log error but don't fail the request
                pass
    
    return db_subscription


@router.delete("/subscriptions/{subscription_id}", response_model=bool)
async def delete_market_data_subscription(
    *,
    db: AsyncSession = Depends(deps.get_db),
    subscription_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a market data subscription
    """
    db_subscription = await market_data_subscription.get(db=db, id=subscription_id)
    
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market data subscription not found"
        )
    
    # Check if user owns the subscription
    if db_subscription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Unsubscribe from market data
    try:
        await market_data_service.unsubscribe(
            source_id=db_subscription.data_source_id,
            symbol=db_subscription.symbol,
            data_type=db_subscription.data_type,
            frequency=db_subscription.frequency,
            client_id=str(current_user.id)
        )
    except MarketDataError as e:
        # Log error but don't fail the request
        pass
    
    # Delete market data subscription
    result = await market_data_subscription.delete(db=db, id=subscription_id)
    
    return result


# Market Data Queries
@router.get("/quotes", response_model=QuoteList)
async def read_quotes(
    *,
    db: AsyncSession = Depends(deps.get_db),
    symbol: str = Query(..., description="Symbol to get quotes for"),
    start_time: Optional[datetime] = Query(None, description="Start time for quotes"),
    end_time: Optional[datetime] = Query(None, description="End time for quotes"),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get quotes for a symbol
    """
    # Set default time range if not provided
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(hours=24)
    
    # Get quotes
    quotes, total = await quote.get_quotes_by_time_range(
        db=db,
        symbol=symbol,
        start_time=start_time,
        end_time=end_time,
        skip=skip,
        limit=limit
    )
    
    return {"items": quotes, "total": total}


@router.get("/trades", response_model=TradeList)
async def read_trades(
    *,
    db: AsyncSession = Depends(deps.get_db),
    symbol: str = Query(..., description="Symbol to get trades for"),
    start_time: Optional[datetime] = Query(None, description="Start time for trades"),
    end_time: Optional[datetime] = Query(None, description="End time for trades"),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get trades for a symbol
    """
    # Set default time range if not provided
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(hours=24)
    
    # Get trades
    trades, total = await trade.get_trades_by_time_range(
        db=db,
        symbol=symbol,
        start_time=start_time,
        end_time=end_time,
        skip=skip,
        limit=limit
    )
    
    return {"items": trades, "total": total}


@router.get("/bars", response_model=BarList)
async def read_bars(
    *,
    db: AsyncSession = Depends(deps.get_db),
    symbol: str = Query(..., description="Symbol to get bars for"),
    frequency: str = Query(..., description="Bar frequency (e.g., 1m, 5m, 1h, 1d)"),
    start_time: Optional[datetime] = Query(None, description="Start time for bars"),
    end_time: Optional[datetime] = Query(None, description="End time for bars"),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get bars for a symbol
    """
    # Set default time range if not provided
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(days=7)
    
    # Get bars
    bars, total = await bar.get_bars_by_time_range(
        db=db,
        symbol=symbol,
        frequency=frequency,
        start_time=start_time,
        end_time=end_time,
        skip=skip,
        limit=limit
    )
    
    return {"items": bars, "total": total}


# WebSocket endpoint for real-time market data
@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: AsyncSession = Depends(deps.get_db)
):
    """
    WebSocket endpoint for real-time market data
    """
    # Authenticate user
    from app.core.security.jwt import decode_access_token
    from app.crud.crud_user import user
    
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        
        if not user_id:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        current_user = await user.get(db=db, id=int(user_id))
        
        if not current_user or not current_user.is_active:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    # Accept connection
    await websocket.accept()
    
    # Generate client ID
    client_id = f"{current_user.id}:{uuid.uuid4()}"
    
    # Register websocket
    await market_data_service.register_websocket(client_id, websocket)
    
    try:
        while True:
            # Wait for messages from client
            data = await websocket.receive_json()
            
            action = data.get("action")
            
            if action == "subscribe":
                source_id = data.get("source_id")
                symbol = data.get("symbol")
                data_type = data.get("data_type")
                frequency = data.get("frequency")
                
                if source_id and symbol and data_type:
                    try:
                        await market_data_service.subscribe(
                            source_id=source_id,
                            symbol=symbol,
                            data_type=data_type,
                            frequency=frequency,
                            client_id=client_id
                        )
                        
                        await websocket.send_json({
                            "type": "subscription",
                            "status": "success",
                            "data": {
                                "source_id": source_id,
                                "symbol": symbol,
                                "data_type": data_type,
                                "frequency": frequency
                            }
                        })
                    except MarketDataError as e:
                        await websocket.send_json({
                            "type": "error",
                            "message": str(e)
                        })
            
            elif action == "unsubscribe":
                source_id = data.get("source_id")
                symbol = data.get("symbol")
                data_type = data.get("data_type")
                frequency = data.get("frequency")
                
                if source_id and symbol and data_type:
                    try:
                        await market_data_service.unsubscribe(
                            source_id=source_id,
                            symbol=symbol,
                            data_type=data_type,
                            frequency=frequency,
                            client_id=client_id
                        )
                        
                        await websocket.send_json({
                            "type": "unsubscription",
                            "status": "success",
                            "data": {
                                "source_id": source_id,
                                "symbol": symbol,
                                "data_type": data_type,
                                "frequency": frequency
                            }
                        })
                    except MarketDataError as e:
                        await websocket.send_json({
                            "type": "error",
                            "message": str(e)
                        })
    
    except WebSocketDisconnect:
        # Unregister websocket
        await market_data_service.unregister_websocket(client_id)
