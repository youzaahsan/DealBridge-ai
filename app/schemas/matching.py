from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.products import ProductOut

class MatchingWeights(BaseModel):
    relevance: Decimal = Field(default=Decimal("0.35"), ge=0, le=1)
    price: Decimal = Field(default=Decimal("0.25"), ge=0, le=1)
    seller_trust: Decimal = Field(default=Decimal("0.15"), ge=0, le=1)
    condition: Decimal = Field(default=Decimal("0.10"), ge=0, le=1)
    location: Decimal = Field(default=Decimal("0.10"), ge=0, le=1)
    availability: Decimal = Field(default=Decimal("0.05"), ge=0, le=1)

class MatchResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    buyer_request_id: int
    product_id: int
    seller_id: int
    total_score: Decimal
    relevance_score: Decimal
    price_score: Decimal
    seller_trust_score: Decimal
    condition_score: Decimal
    location_score: Decimal
    availability_score: Decimal
    match_reasons: str
    product: Optional[ProductOut] = None
    created_at: datetime
