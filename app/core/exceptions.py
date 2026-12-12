from typing import Any, Optional, Dict
from fastapi import HTTPException, status

class DealBridgeException(HTTPException):
    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: Optional[Dict[str, str]] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)

class NotFoundException(DealBridgeException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class ForbiddenException(DealBridgeException):
    def __init__(self, detail: str = "Access forbidden"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)

class UnauthorizedException(DealBridgeException):
    def __init__(self, detail: str = "Authentication required"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )

class BadRequestException(DealBridgeException):
    def __init__(self, detail: str = "Invalid request"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class ConflictException(DealBridgeException):
    def __init__(self, detail: str = "Conflict detected"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)

class RateLimitException(DealBridgeException):
    def __init__(self, detail: str = "Rate limit exceeded. Please try again later.", retry_after: int = 60):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            headers={"Retry-After": str(retry_after)}
        )
        self.retry_after = retry_after

class InventoryShortageException(ConflictException):
    def __init__(self, detail: str = "Insufficient product inventory available for this deal/order."):
        super().__init__(detail=detail)

class InvalidStateTransitionException(BadRequestException):
    def __init__(self, current_state: str, attempted_state: str):
        super().__init__(detail=f"Cannot transition from {current_state} to {attempted_state}")
