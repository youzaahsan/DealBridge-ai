from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.reviews import ReviewCreate, ReviewOut
from app.services.review_service import create_review
from app.core.permissions import get_current_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.post("", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def submit_review(
    request: Request,
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = request.client.host if request.client else None
    return create_review(db, current_user, data, ip_address=ip)
