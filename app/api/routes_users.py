from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User, UserProfile
from app.schemas.users import UserOut, UserProfileUpdate
from app.schemas.auth import PasswordChange
from app.core.permissions import get_current_user
from app.services.auth_service import change_password
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserOut)
def get_my_profile(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit("general_api", str(current_user.id), settings.GENERAL_RATE_LIMIT_MAX, settings.GENERAL_RATE_LIMIT_WINDOW)
    return current_user

@router.patch("/me", response_model=UserOut)
def update_my_profile(
    request: Request,
    update_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit("general_api", str(current_user.id), settings.GENERAL_RATE_LIMIT_MAX, settings.GENERAL_RATE_LIMIT_WINDOW)

    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id, full_name=current_user.email)
        db.add(profile)
        db.flush()

    for field, val in update_data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(profile, field, val.strip() if isinstance(val, str) else val)

    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/me/change-password")
def update_password(
    request: Request,
    pwd_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit("change_pw", str(current_user.id), 5, 300, fail_closed=True)
    change_password(db, current_user, pwd_data.old_password, pwd_data.new_password, ip_address=ip)
    return {"message": "Password updated successfully."}
