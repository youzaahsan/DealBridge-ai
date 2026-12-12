from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.connection import get_db
from app.database.models.deals import Deal
from app.database.models.users import User
from app.schemas.deals import DealOut
from app.core.permissions import get_current_user
from app.core.exceptions import NotFoundException, ForbiddenException

router = APIRouter(prefix="/deals", tags=["Deals"])

@router.get("", response_model=List[DealOut])
def list_my_deals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    deals = db.query(Deal).filter(
        or_(Deal.buyer_id == current_user.id, Deal.seller_id == current_user.id)
    ).order_by(Deal.created_at.desc()).all()
    return deals

@router.get("/{deal_id}", response_model=DealOut)
def get_deal(
    deal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise NotFoundException(f"Deal #{deal_id} not found.")

    if current_user.id not in {deal.buyer_id, deal.seller_id} and not current_user.is_admin:
        raise ForbiddenException("You do not have permission to view this deal snapshot.")

    return deal
