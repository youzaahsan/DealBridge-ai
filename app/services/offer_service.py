from typing import Optional, List
from decimal import Decimal
from sqlalchemy.orm import Session, joinedload
from app.database.models.offers import Offer, OfferHistory, NegotiationMessage
from app.database.models.buyer_requests import BuyerRequest
from app.database.models.products import Product
from app.database.models.users import User
from app.schemas.offers import OfferCreate, OfferCounter, NegotiationMessageCreate
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.core.constants import OfferStatus, BuyerRequestStatus, NotificationType
from app.services.notification_service import create_notification
from app.services.audit_service import log_audit_event

def create_offer(db: Session, seller: User, data: OfferCreate, ip_address: Optional[str] = None) -> Offer:
    buyer_req = db.query(BuyerRequest).filter(BuyerRequest.id == data.buyer_request_id).first()
    if not buyer_req:
        raise NotFoundException(f"Buyer request #{data.buyer_request_id} not found.")

    if buyer_req.status not in {BuyerRequestStatus.OPEN.value, BuyerRequestStatus.MATCHED.value, BuyerRequestStatus.NEGOTIATING.value}:
        raise BadRequestException(f"Cannot submit offers to a request in '{buyer_req.status}' state.")

    if buyer_req.buyer_id == seller.id:
        raise BadRequestException("You cannot submit an offer to your own buyer request.")

    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise NotFoundException(f"Product #{data.product_id} not found.")

    if product.seller_id != seller.id and not seller.is_admin:
        raise ForbiddenException("You can only submit offers for products in your own inventory.")

    if product.stock < data.quantity:
        raise BadRequestException(f"Insufficient stock ({product.stock} available, {data.quantity} requested).")

    if data.offered_price <= Decimal("0"):
        raise BadRequestException("Offered price must be greater than zero.")

    offer = Offer(
        buyer_request_id=buyer_req.id,
        product_id=product.id,
        seller_id=seller.id,
        buyer_id=buyer_req.buyer_id,
        offered_price=data.offered_price,
        quantity=data.quantity,
        delivery_cost=data.delivery_cost,
        valid_until=data.valid_until,
        message=data.message,
        status=OfferStatus.PENDING.value
    )
    db.add(offer)
    db.flush()

    # Append immutable OfferHistory
    history = OfferHistory(
        offer_id=offer.id,
        actor_id=seller.id,
        action="created",
        offered_price=offer.offered_price,
        quantity=offer.quantity,
        delivery_cost=offer.delivery_cost,
        message=offer.message
    )
    db.add(history)

    # Transition buyer request to negotiating
    buyer_req.status = BuyerRequestStatus.NEGOTIATING.value

    db.commit()
    db.refresh(offer)

    # Notify buyer
    create_notification(
        db,
        user_id=buyer_req.buyer_id,
        type=NotificationType.NEW_OFFER,
        title="New Offer Received",
        message=f"Seller offered PKR {offer.offered_price:,.2f} for your request: '{buyer_req.title}'",
        link=f"/offers/{offer.id}"
    )

    log_audit_event(
        db,
        action="offer_created",
        resource_type="offer",
        resource_id=str(offer.id),
        user_id=seller.id,
        details={"offered_price": str(offer.offered_price)},
        ip_address=ip_address
    )
    return offer

def counter_offer(db: Session, offer_id: int, actor: User, counter_data: OfferCounter, ip_address: Optional[str] = None) -> Offer:
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{offer_id} not found.")

    if actor.id not in {offer.buyer_id, offer.seller_id} and not actor.is_admin:
        raise ForbiddenException("Only the buyer or seller can negotiate this offer.")

    if offer.status in {OfferStatus.ACCEPTED.value, OfferStatus.REJECTED.value, OfferStatus.EXPIRED.value}:
        raise BadRequestException(f"Cannot counter an offer that is already {offer.status}.")

    if counter_data.offered_price <= Decimal("0"):
        raise BadRequestException("Counter price must be greater than zero.")

    offer.offered_price = counter_data.offered_price
    if counter_data.delivery_cost is not None:
        offer.delivery_cost = counter_data.delivery_cost
    offer.status = OfferStatus.COUNTERED.value

    # Record immutable history
    history = OfferHistory(
        offer_id=offer.id,
        actor_id=actor.id,
        action="countered",
        offered_price=offer.offered_price,
        quantity=offer.quantity,
        delivery_cost=offer.delivery_cost,
        message=counter_data.message
    )
    db.add(history)

    if counter_data.message:
        msg = NegotiationMessage(
            offer_id=offer.id,
            sender_id=actor.id,
            message=counter_data.message,
            proposed_price=counter_data.offered_price
        )
        db.add(msg)

    db.commit()
    db.refresh(offer)

    recipient_id = offer.seller_id if actor.id == offer.buyer_id else offer.buyer_id
    create_notification(
        db,
        user_id=recipient_id,
        type=NotificationType.COUNTER_OFFER,
        title="Counter Offer Received",
        message=f"Counter proposal: PKR {offer.offered_price:,.2f}",
        link=f"/offers/{offer.id}"
    )

    log_audit_event(
        db,
        action="offer_countered",
        resource_type="offer",
        resource_id=str(offer.id),
        user_id=actor.id,
        details={"counter_price": str(offer.offered_price)},
        ip_address=ip_address
    )
    return offer

def send_negotiation_message(db: Session, offer_id: int, sender: User, msg_data: NegotiationMessageCreate) -> NegotiationMessage:
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{offer_id} not found.")

    if sender.id not in {offer.buyer_id, offer.seller_id} and not sender.is_admin:
        raise ForbiddenException("Only offer participants can send messages.")

    msg = NegotiationMessage(
        offer_id=offer.id,
        sender_id=sender.id,
        message=msg_data.message.strip(),
        proposed_price=msg_data.proposed_price
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    recipient_id = offer.seller_id if sender.id == offer.buyer_id else offer.buyer_id
    create_notification(
        db,
        user_id=recipient_id,
        type=NotificationType.COUNTER_OFFER,
        title="New Message in Negotiation",
        message=f"Message: {msg.message[:50]}...",
        link=f"/offers/{offer.id}"
    )
    return msg

def reject_offer(db: Session, offer_id: int, actor: User, ip_address: Optional[str] = None) -> Offer:
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{offer_id} not found.")

    if actor.id not in {offer.buyer_id, offer.seller_id} and not actor.is_admin:
        raise ForbiddenException("Only offer participants can reject an offer.")

    if offer.status in {OfferStatus.ACCEPTED.value, OfferStatus.REJECTED.value}:
        raise BadRequestException(f"Offer already {offer.status}.")

    offer.status = OfferStatus.REJECTED.value
    db.add(OfferHistory(
        offer_id=offer.id,
        actor_id=actor.id,
        action="rejected",
        offered_price=offer.offered_price,
        quantity=offer.quantity,
        delivery_cost=offer.delivery_cost,
        message="Offer was rejected"
    ))
    db.commit()
    db.refresh(offer)

    recipient_id = offer.seller_id if actor.id == offer.buyer_id else offer.buyer_id
    create_notification(
        db,
        user_id=recipient_id,
        type=NotificationType.OFFER_REJECTED,
        title="Offer Rejected",
        message="Your offer was declined.",
        link=f"/offers/{offer.id}"
    )
    return offer

def get_offer(db: Session, offer_id: int) -> Offer:
    offer = db.query(Offer).options(
        joinedload(Offer.product),
        joinedload(Offer.seller),
        joinedload(Offer.buyer),
        joinedload(Offer.history),
        joinedload(Offer.negotiation_messages)
    ).filter(Offer.id == offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{offer_id} not found.")
    return offer
