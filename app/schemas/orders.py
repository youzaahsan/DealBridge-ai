from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

class OrderCreate(BaseModel):
    deal_id: int
    shipping_address: str = Field(..., min_length=5)
    shipping_city: Optional[str] = None
    contact_phone: Optional[str] = None
    idempotency_key: Optional[str] = None

class OrderStatusUpdate(BaseModel):
    status: str

class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    product_title: str
    quantity: int
    unit_price: float
    subtotal: float

class CommissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    deal_id: int
    order_id: Optional[int] = None
    seller_id: int
    gross_amount: float
    commission_rate: float
    commission_amount: float
    net_seller_amount: float
    status: str
    created_at: datetime

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    deal_id: int
    buyer_id: int
    seller_id: int
    order_number: str
    status: str
    total_amount: float
    commission_amount: float
    seller_payout_amount: float
    currency: str
    shipping_address: str
    shipping_city: Optional[str] = None
    contact_phone: Optional[str] = None
    created_at: datetime
    items: List[OrderItemOut] = []
    commission: Optional[CommissionOut] = None
