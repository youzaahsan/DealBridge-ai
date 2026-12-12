from typing import List
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.connection import get_db
from app.database.models.orders import Order
from app.database.models.users import User
from app.schemas.orders import OrderCreate, OrderOut, OrderStatusUpdate
from app.services.deal_order_service import create_order_from_deal, transition_order_status
from app.core.permissions import get_current_user
from app.core.exceptions import NotFoundException, ForbiddenException
from app.core.rate_limit import rate_limiter

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(
    request: Request,
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    order = create_order_from_deal(db, current_user, order_data, ip_address=ip)
    return order

@router.get("", response_model=List[OrderOut])
def list_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(
        or_(Order.buyer_id == current_user.id, Order.seller_id == current_user.id)
    ).order_by(Order.created_at.desc()).all()
    return orders

@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise NotFoundException(f"Order #{order_id} not found.")

    if current_user.id not in {order.buyer_id, order.seller_id} and not current_user.is_admin:
        raise ForbiddenException("You are not authorized to view this order.")

    return order

@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    request: Request,
    order_id: int,
    status_data: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    order = transition_order_status(db, order_id, status_data.status, current_user, ip_address=ip)
    return order
