from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.products import ProductOut

class OfferCreate(BaseModel):
    buyer_request_id: int
    product_id: int
    offered_price: Decimal = Field(..., gt=0)
    quantity: int = Field(default=1, ge=1)
    delivery_cost: Decimal = Field(default=Decimal("0.00"), ge=0)
    valid_until: Optional[datetime] = None
    message: Optional[str] = None

class OfferCounter(BaseModel):
    offered_price: Decimal = Field(..., gt=0)
    delivery_cost: Optional[Decimal] = Field(default=Decimal("0.00"), ge=0)
    message: Optional[str] = None

class NegotiationMessageCreate(BaseModel):
    message: str = Field(..., min_length=1)
    proposed_price: Optional[Decimal] = Field(None, gt=0)

class NegotiationMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    offer_id: int
    sender_id: int
    message: str
    proposed_price: Optional[float] = None
    created_at: datetime

class OfferHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    offer_id: int
    actor_id: int
    action: str
    offered_price: float
    quantity: int
    delivery_cost: float
    message: Optional[str] = None
    created_at: datetime

class OfferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    buyer_request_id: int
    product_id: int
    seller_id: int
    buyer_id: int
    offered_price: float
    quantity: int
    delivery_cost: float
    valid_until: Optional[datetime] = None
    message: Optional[str] = None
    status: str
    created_at: datetime
    product: Optional[ProductOut] = None
    history: List[OfferHistoryOut] = []
    negotiation_messages: List[NegotiationMessageOut] = []
