from typing import Optional
from sqlalchemy.orm import Session
from app.database.models.reviews import Review
from app.database.models.orders import Order
from app.database.models.users import User
from app.schemas.reviews import ReviewCreate
from app.core.constants import OrderStatus, NotificationType
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException, ConflictException
from app.services.notification_service import create_notification
from app.services.audit_service import log_audit_event

def create_review(
    db: Session,
    reviewer: User,
    data: ReviewCreate,
    ip_address: Optional[str] = None
) -> Review:
    order = db.query(Order).filter(Order.id == data.order_id).first()
    if not order:
        raise NotFoundException(f"Order #{data.order_id} not found.")

    # Business rule: only eligible transactions (DELIVERED or COMPLETED) can be reviewed
    if order.status not in {OrderStatus.DELIVERED.value, OrderStatus.COMPLETED.value}:
        raise BadRequestException(f"Reviews can only be submitted after the order has been delivered or completed. Current status: '{order.status}'.")

    # Determine reviewee
    if reviewer.id == order.buyer_id:
        reviewee_id = order.seller_id
    elif reviewer.id == order.seller_id:
        reviewee_id = order.buyer_id
    else:
        raise ForbiddenException("You can only review orders in which you were a direct participant.")

    # Prevent duplicate reviews
    existing = db.query(Review).filter(
        Review.order_id == order.id,
        Review.reviewer_id == reviewer.id
    ).first()
    if existing:
        raise ConflictException("You have already submitted a review for this order.")

    review = Review(
        order_id=order.id,
        reviewer_id=reviewer.id,
        reviewee_id=reviewee_id,
        rating=data.rating,
        comment=data.comment.strip() if data.comment else None
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    create_notification(
        db,
        user_id=reviewee_id,
        type=NotificationType.REVIEW_RECEIVED,
        title="New Review Received",
        message=f"A {review.rating}-star review was posted for Order #{order.order_number}.",
        link=f"/orders/{order.id}"
    )

    log_audit_event(
        db,
        action="review_created",
        resource_type="review",
        resource_id=str(review.id),
        user_id=reviewer.id,
        details={"order_id": order.id, "rating": review.rating},
        ip_address=ip_address
    )
    return review
