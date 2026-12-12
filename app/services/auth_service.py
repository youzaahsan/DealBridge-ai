from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.database.models.users import User, UserProfile
from app.schemas.auth import UserRegister, UserLogin
from app.core.security import hash_password, verify_password, validate_password_strength, create_access_token, create_password_reset_token, verify_password_reset_token
from app.core.exceptions import BadRequestException, UnauthorizedException, ConflictException, ForbiddenException
from app.services.audit_service import log_audit_event
from app.core.logging import security_logger

def register_user(db: Session, reg_data: UserRegister, ip_address: Optional[str] = None) -> User:
    """Register a new user with their own clean profile."""
    # Enforce password strength
    validate_password_strength(reg_data.password)

    # Check if email is already taken
    existing = db.query(User).filter(User.email == reg_data.email.lower()).first()
    if existing:
        security_logger.warning("Registration attempt with existing email: %s", reg_data.email)
        raise ConflictException("An account with this email address already exists.")

    hashed_pw = hash_password(reg_data.password)
    user = User(
        email=reg_data.email.lower(),
        hashed_password=hashed_pw,
        is_active=True,
        is_verified=True,  # Default active for MVP
        is_admin=False,
        is_seller=True     # Every user can act as both buyer and seller
    )
    db.add(user)
    db.flush()

    # Create distinct profile for this user
    profile = UserProfile(
        user_id=user.id,
        full_name=reg_data.full_name.strip(),
        phone=reg_data.phone.strip() if reg_data.phone else None,
        city=reg_data.city.strip() if reg_data.city else None
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    log_audit_event(
        db,
        action="user_registered",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        details={"email": user.email, "full_name": profile.full_name},
        ip_address=ip_address
    )
    return user

def authenticate_user(db: Session, login_data: UserLogin, ip_address: Optional[str] = None) -> Tuple[User, str]:
    """Authenticate user with constant-time password check and return (user, access_token)."""
    normalized_email = login_data.email.lower().strip()
    user = db.query(User).filter(User.email == normalized_email).first()

    if not user or not verify_password(login_data.password, user.hashed_password):
        security_logger.warning("Failed login attempt for email: %s from IP: %s", normalized_email, ip_address)
        raise UnauthorizedException("Invalid email or password.")

    if not user.is_active:
        security_logger.warning("Login attempt on inactive account: %s", normalized_email)
        raise ForbiddenException("Account is deactivated or suspended.")

    token = create_access_token({
        "sub": str(user.id),
        "email": user.email,
        "is_admin": user.is_admin,
        "is_seller": user.is_seller
    })

    log_audit_event(
        db,
        action="user_login",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        ip_address=ip_address
    )
    return user, token

def request_password_reset(db: Session, email: str, ip_address: Optional[str] = None) -> Optional[str]:
    """Generate a password reset token if the account exists, protecting against enumeration."""
    normalized_email = email.lower().strip()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user:
        # Return None but log subtly to prevent account enumeration
        security_logger.info("Password reset requested for non-existent email: %s", normalized_email)
        return None
    token = create_password_reset_token(normalized_email)
    log_audit_event(
        db,
        action="password_reset_requested",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        ip_address=ip_address
    )
    return token

def reset_password(db: Session, token: str, new_password: str, ip_address: Optional[str] = None) -> User:
    """Reset password using a valid reset token."""
    email = verify_password_reset_token(token)
    validate_password_strength(new_password)

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise BadRequestException("User associated with this reset link no longer exists.")

    user.hashed_password = hash_password(new_password)
    db.commit()

    log_audit_event(
        db,
        action="password_reset_completed",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        ip_address=ip_address
    )
    return user

def change_password(db: Session, user: User, old_password: str, new_password: str, ip_address: Optional[str] = None) -> None:
    """Change password for an authenticated user."""
    if not verify_password(old_password, user.hashed_password):
        raise BadRequestException("Current password is incorrect.")
    validate_password_strength(new_password)
    user.hashed_password = hash_password(new_password)
    db.commit()

    log_audit_event(
        db,
        action="password_changed",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        ip_address=ip_address
    )
