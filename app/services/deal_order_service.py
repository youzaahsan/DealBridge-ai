import uuid
from decimal import Decimal
from typing import Optional, Tuple, List
from sqlalchemy.orm import Session, joinedload
from app.database.models.offers import Offer, OfferHistory
from app.database.models.deals import Deal
from app.database.models.orders import Order, OrderItem, Commission
from app.database.models.products import Product
from app.database.models.delivery import Delivery
from app.database.models.buyer_requests import BuyerRequest
from app.database.models.users import User
from app.schemas.orders import OrderCreate
from app.core.config import settings
from app.core.constants import (
    OfferStatus, DealStatus, OrderStatus, BuyerRequestStatus,
    DeliveryStatus, NotificationType
)
from app.core.exceptions import (
    NotFoundException, ForbiddenException, BadRequestException,
    ConflictException, InventoryShortageException, InvalidStateTransitionException
)
from app.services.notification_service import create_notification
from app.services.audit_service import log_audit_event

VALID_ORDER_TRANSITIONS = {
    OrderStatus.PENDING.value: {OrderStatus.CONFIRMED.value, OrderStatus.CANCELLED.value, OrderStatus.FAILED.value},
    OrderStatus.CONFIRMED.value: {OrderStatus.PROCESSING.value, OrderStatus.CANCELLED.value},
    OrderStatus.PROCESSING.value: {OrderStatus.SHIPPED.value, OrderStatus.CANCELLED.value},
    OrderStatus.SHIPPED.value: {OrderStatus.DELIVERED.value, OrderStatus.RETURNED.value},
    OrderStatus.DELIVERED.value: {OrderStatus.COMPLETED.value, OrderStatus.RETURNED.value},
    OrderStatus.COMPLETED.value: set(),
    OrderStatus.CANCELLED.value: set(),
    OrderStatus.FAILED.value: set(),
    OrderStatus.RETURNED.value: {OrderStatus.REFUNDED.value},
    OrderStatus.REFUNDED.value: set(),
}

def accept_offer_and_create_deal(
    db: Session,
    offer_id: int,
    buyer: User,
    ip_address: Optional[str] = None
) -> Deal:
    """
    Accept an offer atomically:
    1. Lock product row (with_for_update) to verify inventory availability
    2. Check offer validity
    3. Snapshot deal financial values & commission
    4. Mark offer accepted and buyer request closed
    """
    # Check if a deal already exists for this offer
    existing_deal = db.query(Deal).filter(Deal.offer_id == offer_id).first()
    if existing_deal:
        return existing_deal

    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{offer_id} not found.")

    if buyer.id != offer.buyer_id and not buyer.is_admin:
        raise ForbiddenException("Only the buyer can accept this offer.")

    if offer.status in {OfferStatus.ACCEPTED.value, OfferStatus.REJECTED.value, OfferStatus.EXPIRED.value}:
        raise BadRequestException(f"Cannot accept offer that is {offer.status}.")

    # Atomic inventory lock: protect against simultaneous offer acceptance / overselling
    # Using with_for_update() on PostgreSQL; SQLite handles it at transaction level
    try:
        product = db.query(Product).filter(Product.id == offer.product_id).with_for_update().first()
    except Exception:
        product = db.query(Product).filter(Product.id == offer.product_id).first()

    if not product:
        raise NotFoundException("The product associated with this offer no longer exists.")

    if product.stock < offer.quantity:
        raise InventoryShortageException(
            f"Cannot accept offer: insufficient stock. Only {product.stock} items left in stock, but {offer.quantity} were requested."
        )

    # Financial calculations using strict Decimal
    commission_rate = settings.MARKETPLACE_COMMISSION_RATE
    subtotal = offer.offered_price * offer.quantity
    total_amount = subtotal + offer.delivery_cost
    commission_amount = round(subtotal * commission_rate, 2)
    seller_payout_amount = total_amount - commission_amount

    # Create immutable Deal Snapshot
    deal = Deal(
        offer_id=offer.id,
        buyer_request_id=offer.buyer_request_id,
        product_id=product.id,
        seller_id=offer.seller_id,
        buyer_id=buyer.id,
        product_title=product.title,
        product_sku=product.sku,
        quantity=offer.quantity,
        unit_price=offer.offered_price,
        delivery_cost=offer.delivery_cost,
        discount=Decimal("0.00"),
        commission_rate=commission_rate,
        commission_amount=commission_amount,
        total_amount=total_amount,
        seller_payout_amount=seller_payout_amount,
        currency="PKR",
        status=DealStatus.ACTIVE.value
    )
    db.add(deal)

    # Create Commission Record
    comm = Commission(
        deal=deal,
        seller_id=offer.seller_id,
        gross_amount=total_amount,
        commission_rate=commission_rate,
        commission_amount=commission_amount,
        net_seller_amount=seller_payout_amount,
        status="recorded"
    )
    db.add(comm)

    # Update Offer state & History
    offer.status = OfferStatus.ACCEPTED.value
    db.add(OfferHistory(
        offer_id=offer.id,
        actor_id=buyer.id,
        action="accepted",
        offered_price=offer.offered_price,
        quantity=offer.quantity,
        delivery_cost=offer.delivery_cost,
        message="Offer accepted by buyer"
    ))

    # Close Buyer Request
    req = db.query(BuyerRequest).filter(BuyerRequest.id == offer.buyer_request_id).first()
    if req:
        req.status = BuyerRequestStatus.DEAL_CLOSED.value

    db.commit()
    db.refresh(deal)

    # Notify Seller
    create_notification(
        db,
        user_id=offer.seller_id,
        type=NotificationType.OFFER_ACCEPTED,
        title="Offer Accepted! Deal Created",
        message=f"Buyer accepted your offer of PKR {offer.offered_price:,.2f} for '{product.title}'.",
        link=f"/deals/{deal.id}"
    )

    log_audit_event(
        db,
        action="deal_created",
        resource_type="deal",
        resource_id=str(deal.id),
        user_id=buyer.id,
        details={
            "deal_id": deal.id,
            "total_amount": str(deal.total_amount),
            "commission_amount": str(deal.commission_amount)
        },
        ip_address=ip_address
    )
    return deal

def create_order_from_deal(
    db: Session,
    buyer: User,
    order_data: OrderCreate,
    ip_address: Optional[str] = None
) -> Order:
    """
    Create an order from an accepted deal:
    1. Enforce idempotency (duplicate request with same key or same deal returns existing order)
    2. Atomically decrement product inventory (with overselling protection)
    3. Create Order, OrderItem, and Delivery records
    """
    deal = db.query(Deal).filter(Deal.id == order_data.deal_id).first()
    if not deal:
        raise NotFoundException(f"Deal #{order_data.deal_id} not found.")

    if buyer.id != deal.buyer_id and not buyer.is_admin:
        raise ForbiddenException("Only the buyer who made the deal can place this order.")

    # Idempotency check 1: Check by deal_id
    existing_order = db.query(Order).filter(Order.deal_id == deal.id).first()
    if existing_order:
        return existing_order

    # Idempotency check 2: Check by idempotency_key
    if order_data.idempotency_key:
        idemp_order = db.query(Order).filter(Order.idempotency_key == order_data.idempotency_key).first()
        if idemp_order:
            return idemp_order

    # Atomically lock and decrement inventory
    try:
        product = db.query(Product).filter(Product.id == deal.product_id).with_for_update().first()
    except Exception:
        product = db.query(Product).filter(Product.id == deal.product_id).first()

    if not product or product.stock < deal.quantity:
        raise InventoryShortageException(
            f"Cannot create order: insufficient inventory for '{deal.product_title}'."
        )

    # Decrement stock safely
    product.stock -= deal.quantity

    order_num = f"ORD-{uuid.uuid4().hex[:8].upper()}"

    order = Order(
        deal_id=deal.id,
        buyer_id=deal.buyer_id,
        seller_id=deal.seller_id,
        order_number=order_num,
        idempotency_key=order_data.idempotency_key,
        status=OrderStatus.PENDING.value,
        total_amount=deal.total_amount,
        commission_amount=deal.commission_amount,
        seller_payout_amount=deal.seller_payout_amount,
        currency=deal.currency,
        shipping_address=order_data.shipping_address,
        shipping_city=order_data.shipping_city,
        contact_phone=order_data.contact_phone
    )
    db.add(order)
    db.flush()

    # Create OrderItem
    item = OrderItem(
        order_id=order.id,
        product_id=deal.product_id,
        product_title=deal.product_title,
        quantity=deal.quantity,
        unit_price=deal.unit_price,
        subtotal=deal.unit_price * deal.quantity
    )
    db.add(item)

    # Link commission to this order
    comm = db.query(Commission).filter(Commission.deal_id == deal.id).first()
    if comm:
        comm.order_id = order.id

    # Create Delivery record
    delivery = Delivery(
        order_id=order.id,
        status=DeliveryStatus.PENDING.value,
        shipping_fee=deal.delivery_cost,
        shipping_address=order_data.shipping_address
    )
    db.add(delivery)

    db.commit()
    db.refresh(order)

    # Notifications
    create_notification(
        db,
        user_id=deal.seller_id,
        type=NotificationType.ORDER_STATUS,
        title="New Order Received",
        message=f"Order #{order.order_number} was created for PKR {order.total_amount:,.2f}.",
        link=f"/orders/{order.id}"
    )

    log_audit_event(
        db,
        action="order_created",
        resource_type="order",
        resource_id=str(order.id),
        user_id=buyer.id,
        details={"order_number": order.order_number, "total_amount": str(order.total_amount)},
        ip_address=ip_address
    )
    return order

def transition_order_status(
    db: Session,
    order_id: int,
    new_status: str,
    actor: User,
    ip_address: Optional[str] = None
) -> Order:
    order = db.query(Order).options(
        joinedload(Order.items),
        joinedload(Order.deal)
    ).filter(Order.id == order_id).first()
    if not order:
        raise NotFoundException(f"Order #{order_id} not found.")

    if actor.id not in {order.buyer_id, order.seller_id} and not actor.is_admin:
        raise ForbiddenException("You are not authorized to update this order's status.")

    allowed_transitions = VALID_ORDER_TRANSITIONS.get(order.status, set())
    if new_status not in allowed_transitions and not actor.is_admin:
        raise InvalidStateTransitionException(order.status, new_status)

    old_status = order.status
    order.status = new_status

    # If order is cancelled, restore inventory
    if new_status == OrderStatus.CANCELLED.value and old_status != OrderStatus.CANCELLED.value:
        for it in order.items:
            prod = db.query(Product).filter(Product.id == it.product_id).first()
            if prod:
                prod.stock += it.quantity

    db.commit()
    db.refresh(order)

    # Notify counterpart
    target_id = order.seller_id if actor.id == order.buyer_id else order.buyer_id
    create_notification(
        db,
        user_id=target_id,
        type=NotificationType.ORDER_STATUS,
        title="Order Status Updated",
        message=f"Order #{order.order_number} is now '{new_status}'.",
        link=f"/orders/{order.id}"
    )

    log_audit_event(
        db,
        action="order_status_updated",
        resource_type="order",
        resource_id=str(order.id),
        user_id=actor.id,
        details={"old_status": old_status, "new_status": new_status},
        ip_address=ip_address
    )
    return order
