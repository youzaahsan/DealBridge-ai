from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.disputes import DisputeCreate, DisputeResolve, DisputeOut
from app.services.dispute_service import create_dispute, resolve_dispute
from app.core.permissions import get_current_user, require_admin

router = APIRouter(prefix="/disputes", tags=["Disputes"])

@router.post("", response_model=DisputeOut, status_code=status.HTTP_201_CREATED)
def open_dispute(
    request: Request,
    data: DisputeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = request.client.host if request.client else None
    return create_dispute(db, current_user, data, ip_address=ip)

@router.patch("/{dispute_id}/resolve", response_model=DisputeOut)
def resolve_marketplace_dispute(
    request: Request,
    dispute_id: int,
    data: DisputeResolve,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    ip = request.client.host if request.client else None
    return resolve_dispute(db, dispute_id, admin_user, data, ip_address=ip)
