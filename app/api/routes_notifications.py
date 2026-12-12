from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.notifications import NotificationOut
from app.services.notification_service import (
    get_user_notifications, mark_notification_as_read, mark_all_notifications_as_read
)
from app.core.permissions import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("", response_model=List[NotificationOut])
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_user_notifications(db, current_user.id)

@router.patch("/{notification_id}/read")
def read_notification(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success = mark_notification_as_read(db, notification_id, current_user.id)
    return {"success": success}

@router.post("/read-all")
def read_all_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = mark_all_notifications_as_read(db, current_user.id)
    return {"marked_read": count}
