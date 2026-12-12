import json
from typing import Optional, Any
from sqlalchemy.orm import Session
from app.database.models.audit import AuditLog
from app.core.logging import audit_logger

def log_audit_event(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    user_id: Optional[int] = None,
    details: Optional[dict] = None,
    ip_address: Optional[str] = None
) -> AuditLog:
    """Safely log an audit record to the database and audit logger."""
    sanitized_details = None
    if details:
        # Sanitize sensitive fields if present
        clean_dict = {
            k: v for k, v in details.items()
            if k.lower() not in {"password", "token", "secret", "cvv", "key"}
        }
        sanitized_details = json.dumps(clean_dict)
    
    audit_entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        details=sanitized_details,
        ip_address=ip_address
    )
    db.add(audit_entry)
    db.commit()
    db.refresh(audit_entry)
    
    audit_logger.info(
        "AUDIT: action=%s resource=%s id=%s user_id=%s ip=%s",
        action, resource_type, resource_id, user_id, ip_address
    )
    return audit_entry
