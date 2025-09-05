"""
API endpoints for broker webhooks
"""
from typing import Dict, Any, Optional
import hmac
import hashlib
import base64
import logging
from fastapi import APIRouter, Depends, HTTPException, Request, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.broker_integration import broker_integration_service
from app.core.config import settings
from app.crud.crud_broker_connection import broker_connection
from app.crud.crud_webhook_event import webhook_event
from app.models.broker import BrokerType
from app.schemas.webhook import WebhookEventCreate, WebhookEventResponse

logger = logging.getLogger(__name__)
router = APIRouter()


async def verify_alpaca_signature(request: Request, signature: str) -> bool:
    """
    Verify Alpaca webhook signature
    """
    if not settings.ALPACA_WEBHOOK_SECRET:
        logger.warning("ALPACA_WEBHOOK_SECRET not set, skipping signature verification")
        return True
    
    body = await request.body()
    
    # Create HMAC signature using webhook secret
    digest = hmac.new(
        key=settings.ALPACA_WEBHOOK_SECRET.encode(),
        msg=body,
        digestmod=hashlib.sha256
    ).digest()
    
    computed_signature = base64.b64encode(digest).decode()
    
    return hmac.compare_digest(signature, computed_signature)


async def verify_tradier_signature(request: Request, signature: str) -> bool:
    """
    Verify Tradier webhook signature
    """
    if not settings.TRADIER_WEBHOOK_SECRET:
        logger.warning("TRADIER_WEBHOOK_SECRET not set, skipping signature verification")
        return True
    
    body = await request.body()
    
    # Create HMAC signature using webhook secret
    digest = hmac.new(
        key=settings.TRADIER_WEBHOOK_SECRET.encode(),
        msg=body,
        digestmod=hashlib.sha256
    ).digest()
    
    computed_signature = base64.b64encode(digest).decode()
    
    return hmac.compare_digest(signature, computed_signature)


@router.post("/alpaca", response_model=WebhookEventResponse)
async def alpaca_webhook(
    request: Request,
    db: AsyncSession = Depends(deps.get_db),
    x_alpaca_signature: Optional[str] = Header(None)
):
    """
    Handle Alpaca webhook events
    """
    # Verify signature if provided
    if x_alpaca_signature and not await verify_alpaca_signature(request, x_alpaca_signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature"
        )
    
    # Parse webhook payload
    payload = await request.json()
    
    # Extract event data
    event_type = payload.get("event")
    if not event_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing event type"
        )
    
    # Create webhook event record
    webhook_data = WebhookEventCreate(
        broker_type=BrokerType.ALPACA,
        event_type=event_type,
        payload=payload
    )
    
    # Store webhook event
    event = await webhook_event.create(db=db, obj_in=webhook_data)
    
    # Process webhook event
    await process_alpaca_webhook(db, event_type, payload)
    
    return WebhookEventResponse(
        id=event.id,
        status="processed",
        message=f"Processed {event_type} event"
    )


@router.post("/tradier", response_model=WebhookEventResponse)
async def tradier_webhook(
    request: Request,
    db: AsyncSession = Depends(deps.get_db),
    x_tradier_signature: Optional[str] = Header(None)
):
    """
    Handle Tradier webhook events
    """
    # Verify signature if provided
    if x_tradier_signature and not await verify_tradier_signature(request, x_tradier_signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature"
        )
    
    # Parse webhook payload
    payload = await request.json()
    
    # Extract event data
    event_type = payload.get("type")
    if not event_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing event type"
        )
    
    # Create webhook event record
    webhook_data = WebhookEventCreate(
        broker_type=BrokerType.TRADIER,
        event_type=event_type,
        payload=payload
    )
    
    # Store webhook event
    event = await webhook_event.create(db=db, obj_in=webhook_data)
    
    # Process webhook event
    await process_tradier_webhook(db, event_type, payload)
    
    return WebhookEventResponse(
        id=event.id,
        status="processed",
        message=f"Processed {event_type} event"
    )


async def process_alpaca_webhook(
    db: AsyncSession,
    event_type: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Alpaca webhook event
    """
    # Extract account ID
    account_id = payload.get("account_id")
    if not account_id:
        logger.error(f"Missing account_id in Alpaca webhook: {payload}")
        return
    
    # Find broker connection for this account
    connections = await broker_connection.get_by_account_number(
        db=db,
        account_number=account_id,
        broker_type=BrokerType.ALPACA
    )
    
    if not connections:
        logger.error(f"No broker connection found for Alpaca account: {account_id}")
        return
    
    # Process based on event type
    if event_type == "trade_update":
        await process_alpaca_trade_update(db, connections[0].id, payload)
    elif event_type == "account_update":
        await process_alpaca_account_update(db, connections[0].id, payload)
    else:
        logger.info(f"Unhandled Alpaca event type: {event_type}")


async def process_tradier_webhook(
    db: AsyncSession,
    event_type: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Tradier webhook event
    """
    # Extract account ID
    account_id = payload.get("account_id") or payload.get("account", {}).get("id")
    if not account_id:
        logger.error(f"Missing account_id in Tradier webhook: {payload}")
        return
    
    # Find broker connection for this account
    connections = await broker_connection.get_by_account_number(
        db=db,
        account_number=account_id,
        broker_type=BrokerType.TRADIER
    )
    
    if not connections:
        logger.error(f"No broker connection found for Tradier account: {account_id}")
        return
    
    # Process based on event type
    if event_type == "order":
        await process_tradier_order_update(db, connections[0].id, payload)
    elif event_type == "trade":
        await process_tradier_trade_update(db, connections[0].id, payload)
    elif event_type == "account":
        await process_tradier_account_update(db, connections[0].id, payload)
    else:
        logger.info(f"Unhandled Tradier event type: {event_type}")


async def process_alpaca_trade_update(
    db: AsyncSession,
    connection_id: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Alpaca trade update event
    """
    # Get broker integration
    integration = await broker_integration_service.get_integration(connection_id)
    if not integration:
        logger.error(f"No integration found for connection: {connection_id}")
        return
    
    # Extract trade data
    trade_data = payload.get("data", {})
    order_id = trade_data.get("order", {}).get("id")
    if not order_id:
        logger.error(f"Missing order_id in Alpaca trade update: {payload}")
        return
    
    # Update order status
    await integration.update_order_from_webhook(order_id, trade_data)


async def process_alpaca_account_update(
    db: AsyncSession,
    connection_id: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Alpaca account update event
    """
    # Get broker integration
    integration = await broker_integration_service.get_integration(connection_id)
    if not integration:
        logger.error(f"No integration found for connection: {connection_id}")
        return
    
    # Extract account data
    account_data = payload.get("data", {})
    
    # Update account information
    await integration.update_account_from_webhook(account_data)


async def process_tradier_order_update(
    db: AsyncSession,
    connection_id: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Tradier order update event
    """
    # Get broker integration
    integration = await broker_integration_service.get_integration(connection_id)
    if not integration:
        logger.error(f"No integration found for connection: {connection_id}")
        return
    
    # Extract order data
    order_data = payload.get("order", {})
    order_id = order_data.get("id")
    if not order_id:
        logger.error(f"Missing order_id in Tradier order update: {payload}")
        return
    
    # Update order status
    await integration.update_order_from_webhook(order_id, order_data)


async def process_tradier_trade_update(
    db: AsyncSession,
    connection_id: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Tradier trade update event
    """
    # Get broker integration
    integration = await broker_integration_service.get_integration(connection_id)
    if not integration:
        logger.error(f"No integration found for connection: {connection_id}")
        return
    
    # Extract trade data
    trade_data = payload.get("trade", {})
    order_id = trade_data.get("order_id")
    if not order_id:
        logger.error(f"Missing order_id in Tradier trade update: {payload}")
        return
    
    # Update order with trade information
    await integration.update_trade_from_webhook(order_id, trade_data)


async def process_tradier_account_update(
    db: AsyncSession,
    connection_id: str,
    payload: Dict[str, Any]
) -> None:
    """
    Process Tradier account update event
    """
    # Get broker integration
    integration = await broker_integration_service.get_integration(connection_id)
    if not integration:
        logger.error(f"No integration found for connection: {connection_id}")
        return
    
    # Extract account data
    account_data = payload.get("account", {})
    
    # Update account information
    await integration.update_account_from_webhook(account_data)
