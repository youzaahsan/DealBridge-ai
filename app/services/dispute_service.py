from typing import Optional, List
from sqlalchemy.orm import Session
from app.database.models.disputes import Dispute
from app.database.models.orders import Order
from app.database.models.users import User
from app.schemas.disputes import DisputeCreate, DisputeResolve
from app.core.constants import DisputeStatus, NotificationType
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.services.notification_service import create_notification
from app.services.audit_service import log_audit_event

def create_dispute(
    db: Session,
    user: User,
    data: DisputeCreate,
    ip_address: Optional[str] = None
) -> Dispute:
    order = db.query(Order).filter(Order.id == data.order_id).first()
    if not order:
        raise NotFoundException(f"Order #{data.order_id} not found.")

    if user.id not in {order.buyer_id, order.seller_id} and not user.is_admin:
        raise ForbiddenException("Only participants in this order can open a dispute.")

    against_id = order.seller_id if user.id == order.buyer_id else order.buyer_id

    dispute = Dispute(
        order_id=order.id,
        raised_by_id=user.id,
        against_id=against_id,
        reason=data.reason.strip(),
        description=data.description.strip(),
        status=DisputeStatus.OPEN.value
    )
    db.add(dispute)
    db.commit()
    db.refresh(dispute)

    create_notification(
        db,
        user_id=against_id,
        type=NotificationType.DISPUTE_UPDATE,
        title="Dispute Opened",
        message=f"A dispute was opened for Order #{order.order_number}: {dispute.reason}",
        link=f"/orders/{order.id}"
    )

    log_audit_event(
        db,
        action="dispute_created",
        resource_type="dispute",
        resource_id=str(dispute.id),
        user_id=user.id,
        details={"order_id": order.id, "reason": dispute.reason},
        ip_address=ip_address
    )
    return dispute

def resolve_dispute(
    db: Session,
    dispute_id: int,
    admin_user: User,
    data: DisputeResolve,
    ip_address: Optional[str] = None
) -> Dispute:
    if not admin_user.is_admin:
        raise ForbiddenException("Administrator privileges required to resolve disputes.")

    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise NotFoundException(f"Dispute #{dispute_id} not found.")

    dispute.status = data.status
    dispute.resolution = data.resolution.strip()
    dispute.resolved_by_id = admin_user.id
    db.commit()
    db.refresh(dispute)

    # Notify both parties
    for party_id in [dispute.raised_by_id, dispute.against_id]:
        create_notification(
            db,
            user_id=party_id,
            type=NotificationType.DISPUTE_UPDATE,
            title="Dispute Resolution Update",
            message=f"Dispute #{dispute.id} marked as '{dispute.status}': {dispute.resolution}",
            link=f"/orders/{dispute.order_id}"
        )

    log_audit_event(
        db,
        action="dispute_resolved",
        resource_type="dispute",
        resource_id=str(dispute.id),
        user_id=admin_user.id,
        details={"status": dispute.status, "resolution": dispute.resolution},
        ip_address=ip_address
    )
    return dispute
