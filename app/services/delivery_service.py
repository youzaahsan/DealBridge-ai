from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from app.database.models.delivery import Delivery
from app.database.models.orders import Order
from app.database.models.users import User
from app.schemas.delivery import DeliveryUpdate
from app.core.constants import DeliveryStatus, OrderStatus, NotificationType
from app.core.exceptions import NotFoundException, ForbiddenException
from app.services.notification_service import create_notification
from app.services.audit_service import log_audit_event

def update_delivery(
    db: Session,
    delivery_id: int,
    actor: User,
    data: DeliveryUpdate,
    ip_address: Optional[str] = None
) -> Delivery:
    delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not delivery:
        raise NotFoundException(f"Delivery #{delivery_id} not found.")

    order = db.query(Order).filter(Order.id == delivery.order_id).first()
    if not order:
        raise NotFoundException("Associated order not found.")

    if actor.id != order.seller_id and not actor.is_admin:
        raise ForbiddenException("Only the seller or admin can update delivery details.")

    if data.tracking_number:
        delivery.tracking_number = data.tracking_number.strip()
    if data.courier_name:
        delivery.courier_name = data.courier_name.strip()
    if data.shipping_fee is not None:
        delivery.shipping_fee = data.shipping_fee
    if data.estimated_delivery:
        delivery.estimated_delivery = data.estimated_delivery

    if data.status:
        delivery.status = data.status
        now = datetime.now(timezone.utc)
        if data.status in {DeliveryStatus.IN_TRANSIT.value, DeliveryStatus.PICKED_UP.value} and not delivery.shipped_at:
            delivery.shipped_at = now
            order.status = OrderStatus.SHIPPED.value
        elif data.status == DeliveryStatus.DELIVERED.value:
            delivery.delivered_at = now
            order.status = OrderStatus.DELIVERED.value

    db.commit()
    db.refresh(delivery)

    # Notify buyer
    create_notification(
        db,
        user_id=order.buyer_id,
        type=NotificationType.DELIVERY_UPDATE,
        title="Delivery Status Updated",
        message=f"Order #{order.order_number} delivery status: {delivery.status} (Courier: {delivery.courier_name}).",
        link=f"/orders/{order.id}"
    )

    log_audit_event(
        db,
        action="delivery_updated",
        resource_type="delivery",
        resource_id=str(delivery.id),
        user_id=actor.id,
        details={"status": delivery.status, "tracking": delivery.tracking_number},
        ip_address=ip_address
    )
    return delivery
