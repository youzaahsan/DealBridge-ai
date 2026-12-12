from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, PasswordResetRequest, PasswordResetConfirm
from app.schemas.users import UserOut
from app.services.auth_service import register_user, authenticate_user, request_password_reset, reset_password
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(request: Request, reg_data: UserRegister, db: Session = Depends(get_db)):
    ip = rate_limiter.get_client_ip(request)
    # Enforce registration rate limit (5 attempts/hour/IP) with fail_closed protection
    rate_limiter.check_rate_limit(
        "register",
        ip,
        settings.REGISTER_RATE_LIMIT_MAX,
        settings.REGISTER_RATE_LIMIT_WINDOW,
        fail_closed=True
    )
    user = register_user(db, reg_data, ip_address=ip)
    return user

@router.post("/login", response_model=TokenResponse)
def login(request: Request, response: Response, login_data: UserLogin, db: Session = Depends(get_db)):
    ip = rate_limiter.get_client_ip(request)
    norm_email = login_data.email.lower().strip()

    # Enforce IP abuse protection
    rate_limiter.check_rate_limit(
        "login_ip",
        ip,
        settings.LOGIN_RATE_LIMIT_MAX * 4,
        settings.LOGIN_RATE_LIMIT_WINDOW,
        fail_closed=True
    )
    # Enforce account-level rate limit (5 attempts/15 min per account identifier)
    rate_limiter.check_rate_limit(
        "login_account",
        norm_email,
        settings.LOGIN_RATE_LIMIT_MAX,
        settings.LOGIN_RATE_LIMIT_WINDOW,
        fail_closed=True
    )

    user, token = authenticate_user(db, login_data, ip_address=ip)

    # Set secure HttpOnly cookie
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=settings.COOKIE_HTTPONLY,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    full_name = user.profile.full_name if user.profile else user.email
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=full_name,
        is_admin=user.is_admin
    )

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(settings.COOKIE_NAME)
    return {"message": "Successfully logged out."}

@router.post("/forgot-password")
def forgot_password(request: Request, data: PasswordResetRequest, db: Session = Depends(get_db)):
    ip = rate_limiter.get_client_ip(request)
    # 3 attempts / 15 min per IP/account
    rate_limiter.check_rate_limit(
        "forgot_pw_ip",
        ip,
        settings.FORGOT_PASSWORD_RATE_LIMIT_MAX,
        settings.FORGOT_PASSWORD_RATE_LIMIT_WINDOW,
        fail_closed=True
    )
    rate_limiter.check_rate_limit(
        "forgot_pw_acc",
        data.email.lower().strip(),
        settings.FORGOT_PASSWORD_RATE_LIMIT_MAX,
        settings.FORGOT_PASSWORD_RATE_LIMIT_WINDOW,
        fail_closed=True
    )
    reset_token = request_password_reset(db, data.email, ip_address=ip)
    # In real deployment, token is emailed. For MVP response, return success message (and token for test convenience)
    return {
        "message": "If this email is registered, a password reset link has been dispatched.",
        "reset_token": reset_token
    }

@router.post("/reset-password")
def confirm_reset_password(request: Request, data: PasswordResetConfirm, db: Session = Depends(get_db)):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit(
        "reset_pw",
        ip,
        settings.FORGOT_PASSWORD_RATE_LIMIT_MAX,
        settings.FORGOT_PASSWORD_RATE_LIMIT_WINDOW,
        fail_closed=True
    )
    user = reset_password(db, data.token, data.new_password, ip_address=ip)
    return {"message": "Password successfully updated. You may now log in with your new password."}
