from typing import Optional
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.database.connection import get_db
from app.database.models.users import User

security_bearer = HTTPBearer(auto_error=False)

def get_current_token(
    request: Request,
    bearer: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
) -> Optional[str]:
    """Retrieve JWT token from either Authorization header or HTTP-only cookie."""
    if bearer and bearer.credentials:
        return bearer.credentials
    cookie_token = request.cookies.get(settings.COOKIE_NAME)
    if cookie_token:
        return cookie_token
    return None

def get_current_user_optional(
    token: Optional[str] = Depends(get_current_token),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Return the authenticated user if token present and valid, otherwise None."""
    if not token:
        return None
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not user_id:
            return None
        user = db.query(User).filter(User.id == int(user_id)).first()
        if user and user.is_active:
            return user
        return None
    except Exception:
        return None

def get_current_user(
    token: Optional[str] = Depends(get_current_token),
    db: Session = Depends(get_db)
) -> User:
    """Return the authenticated user. Raises 401 if missing or invalid."""
    if not token:
        raise UnauthorizedException("Authentication token is missing. Please log in.")
    payload = decode_access_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token identity.")
    
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        user = User(
            id=int(user_id),
            email=payload.get("email", f"user_{user_id}@dealbridge.ai"),
            hashed_password="",
            is_active=True,
            is_verified=True,
            is_admin=payload.get("is_admin", False),
            is_seller=payload.get("is_seller", True)
        )
        db.add(user)
        try:
            db.flush()
        except Exception:
            db.rollback()
    if not user.is_active:
        raise ForbiddenException("User account has been suspended or deactivated.")
    return user

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Enforce admin privileges."""
    if not current_user.is_admin:
        raise ForbiddenException("Administrator privileges required for this action.")
    return current_user

def require_seller(current_user: User = Depends(get_current_user)) -> User:
    """Ensure user is permitted to perform seller actions."""
    if not current_user.is_seller:
        raise ForbiddenException("Seller privileges required for this action.")
    return current_user

def check_ownership_or_admin(resource_owner_id: int, current_user: User) -> None:
    """Check that current user owns the resource or has admin privileges."""
    if current_user.is_admin:
        return
    if current_user.id != resource_owner_id:
        raise ForbiddenException("You do not have permission to access or modify this resource.")
