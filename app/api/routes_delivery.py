from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.delivery import DeliveryUpdate, DeliveryOut
from app.services.delivery_service import update_delivery
from app.core.permissions import get_current_user

router = APIRouter(prefix="/delivery", tags=["Delivery"])

@router.patch("/{delivery_id}", response_model=DeliveryOut)
def update_delivery_details(
    request: Request,
    delivery_id: int,
    data: DeliveryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = request.client.host if request.client else None
    return update_delivery(db, delivery_id, current_user, data, ip_address=ip)
