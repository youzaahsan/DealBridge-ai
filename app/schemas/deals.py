from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

class DealOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    offer_id: int
    buyer_request_id: int
    product_id: int
    seller_id: int
    buyer_id: int
    product_title: str
    product_sku: Optional[str] = None
    quantity: int
    unit_price: float
    delivery_cost: float
    discount: float
    commission_rate: float
    commission_amount: float
    total_amount: float
    seller_payout_amount: float
    currency: str
    status: str
    created_at: datetime
