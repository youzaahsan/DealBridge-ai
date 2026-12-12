from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

class DeliveryUpdate(BaseModel):
    status: Optional[str] = None
    tracking_number: Optional[str] = None
    courier_name: Optional[str] = None
    shipping_fee: Optional[Decimal] = None
    estimated_delivery: Optional[datetime] = None

class DeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    tracking_number: Optional[str] = None
    courier_name: Optional[str] = None
    status: str
    shipping_fee: Decimal
    shipping_address: str
    estimated_delivery: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    created_at: datetime
