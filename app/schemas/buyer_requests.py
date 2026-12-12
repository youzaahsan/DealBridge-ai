from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.products import CategoryOut

class StructuredRequirement(BaseModel):
    category: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[str] = None
    min_budget: Optional[Decimal] = None
    max_budget: Optional[Decimal] = None
    location: Optional[str] = None
    quantity: int = 1
    key_features: List[str] = []
    confidence_score: float = 1.0

class BuyerRequestCreate(BaseModel):
    original_request: str = Field(..., min_length=5, description="Buyer natural-language requirement")
    title: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[str] = None
    min_budget: Optional[Decimal] = None
    max_budget: Optional[Decimal] = None
    location: Optional[str] = None
    quantity: int = Field(default=1, ge=1)
    preferences: Optional[str] = None

class BuyerRequestUpdate(BaseModel):
    title: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[str] = None
    min_budget: Optional[Decimal] = None
    max_budget: Optional[Decimal] = None
    location: Optional[str] = None
    quantity: Optional[int] = None
    preferences: Optional[str] = None
    status: Optional[str] = None

class BuyerRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    buyer_id: int
    category_id: Optional[int] = None
    title: str
    original_request: str
    brand: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[str] = None
    min_budget: Optional[Decimal] = None
    max_budget: Decimal
    location: Optional[str] = None
    quantity: int
    preferences: Optional[str] = None
    structured_data: Optional[str] = None
    status: str
    created_at: datetime
    category: Optional[CategoryOut] = None
