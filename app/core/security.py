import re
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import UnauthorizedException, BadRequestException

def hash_password(password: str) -> str:
    """Hash a password using bcrypt with a salt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a bcrypt hash in constant time."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False

def validate_password_strength(password: str) -> None:
    """
    Enforce strong password policy:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit or special symbol
    """
    if len(password) < 8:
        raise BadRequestException("Password must be at least 8 characters long.")
    if not re.search(r"[A-Z]", password):
        raise BadRequestException("Password must contain at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise BadRequestException("Password must contain at least one lowercase letter.")
    if not re.search(r"[\d\W_]", password):
        raise BadRequestException("Password must contain at least one number or special character.")

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a signed JWT access token."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": now,
        "iss": "dealbridge-ai"
    })
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            issuer="dealbridge-ai"
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Access token has expired.")
    except jwt.InvalidTokenError:
        raise UnauthorizedException("Invalid access token.")

def create_password_reset_token(email: str) -> str:
    """Create a short-lived token for password reset (15 minutes)."""
    return create_access_token(
        data={"sub": email, "type": "password_reset"},
        expires_delta=timedelta(minutes=15)
    )

def verify_password_reset_token(token: str) -> str:
    """Verify password reset token and return email."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            issuer="dealbridge-ai"
        )
        if payload.get("type") != "password_reset":
            raise BadRequestException("Invalid reset token type.")
        email = payload.get("sub")
        if not email:
            raise BadRequestException("Invalid reset token payload.")
        return email
    except jwt.ExpiredSignatureError:
        raise BadRequestException("Password reset link has expired.")
    except jwt.InvalidTokenError:
        raise BadRequestException("Invalid password reset link.")
