from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.payments import PaymentCreate, PaymentOut, WebhookPayload
from app.services.payment_service import record_payment, process_payment_webhook
from app.core.permissions import get_current_user
from app.core.rate_limit import rate_limiter

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
def submit_payment(
    request: Request,
    data: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    return record_payment(db, current_user, data, ip_address=ip)

@router.post("/webhook", response_model=PaymentOut)
async def payment_webhook(
    request: Request,
    payload: WebhookPayload,
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    raw_body = await request.body()
    return process_payment_webhook(db, raw_body, payload, ip_address=ip)
