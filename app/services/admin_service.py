from decimal import Decimal
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.models.users import User
from app.database.models.products import Product
from app.database.models.buyer_requests import BuyerRequest
from app.database.models.deals import Deal
from app.database.models.orders import Order
from app.database.models.disputes import Dispute
from app.database.models.audit import AuditLog
from app.core.constants import DisputeStatus, DealStatus

def get_marketplace_analytics(db: Session) -> Dict[str, Any]:
    """Calculate 100% authentic real-time marketplace metrics from database queries."""
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_sellers = db.query(func.count(func.distinct(Product.seller_id))).scalar() or 0
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_requests = db.query(func.count(BuyerRequest.id)).scalar() or 0
    total_deals = db.query(func.count(Deal.id)).scalar() or 0
    total_orders = db.query(func.count(Order.id)).scalar() or 0

    # Financial sums
    gtv_sum = db.query(func.sum(Deal.total_amount)).filter(Deal.status != DealStatus.CANCELLED.value).scalar()
    commission_sum = db.query(func.sum(Deal.commission_amount)).filter(Deal.status != DealStatus.CANCELLED.value).scalar()

    gross_transaction_value = Decimal(str(gtv_sum or 0.00))
    commission_revenue = Decimal(str(commission_sum or 0.00))

    pending_disputes = db.query(func.count(Dispute.id)).filter(Dispute.status == DisputeStatus.OPEN.value).scalar() or 0

    return {
        "total_users": total_users,
        "active_sellers": total_sellers,
        "total_products": total_products,
        "total_buyer_requests": total_requests,
        "successful_deals": total_deals,
        "total_orders": total_orders,
        "gross_transaction_value": gross_transaction_value,
        "commission_revenue": commission_revenue,
        "pending_disputes": pending_disputes,
        "currency": "PKR"
    }

def get_recent_audit_logs(db: Session, limit: int = 50) -> List[AuditLog]:
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
