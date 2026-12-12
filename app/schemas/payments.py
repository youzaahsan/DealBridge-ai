from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class PaymentCreate(BaseModel):
    order_id: int
    payment_method: str = Field(default="cod", description="cod, bank_transfer, online")
    transaction_reference: Optional[str] = None
    payment_proof_url: Optional[str] = None
    idempotency_key: Optional[str] = None

class WebhookPayload(BaseModel):
    event_type: str
    order_id: int
    amount: Decimal
    currency: str = "PKR"
    signature: str
    idempotency_key: str

class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    payer_id: int
    amount: float
    currency: str
    payment_method: str
    status: str
    transaction_reference: Optional[str] = None
    payment_proof_url: Optional[str] = None
    created_at: datetime

