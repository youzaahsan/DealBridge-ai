from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.users import UserOut
from app.services.admin_service import get_marketplace_analytics, get_recent_audit_logs
from app.core.permissions import require_admin
from app.core.exceptions import NotFoundException

router = APIRouter(prefix="/admin", tags=["Admin Operations"])

@router.get("/analytics")
def admin_analytics(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    return get_marketplace_analytics(db)

@router.get("/audit-logs")
def view_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    logs = get_recent_audit_logs(db, limit=limit)
    return logs

@router.get("/users", response_model=List[UserOut])
def list_all_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * page_size
    return db.query(User).order_by(User.created_at.desc()).offset(offset).limit(page_size).all()

@router.patch("/users/{user_id}/status")
def toggle_user_status(
    user_id: int,
    is_active: bool,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise NotFoundException(f"User #{user_id} not found.")
    target.is_active = is_active
    db.commit()
    return {"message": f"User #{user_id} active status updated to {is_active}."}
