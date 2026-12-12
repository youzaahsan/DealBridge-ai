from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class RequirementAnalysisInput(BaseModel):
    text: str = Field(..., min_length=5, description="Buyer natural language text")

class RequirementAnalysisResult(BaseModel):
    category: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[str] = None
    min_budget: Optional[Decimal] = None
    max_budget: Optional[Decimal] = None
    location: Optional[str] = None
    quantity: int = 1
    key_features: List[str] = []
    confidence_score: float = 1.0
    summary: str = ""

class NegotiationAssistInput(BaseModel):
    offer_id: int
    context: Optional[str] = None

class NegotiationAssistOutput(BaseModel):
    recommended_action: str  # "accept", "counter", "reject"
    recommended_price: Optional[Decimal] = None
    rationale: str
    suggested_message: str

class ProductComparisonInput(BaseModel):
    product_ids: List[int] = Field(..., min_length=2, max_length=5)

class ProductComparisonItem(BaseModel):
    id: int
    title: str
    price: Decimal
    condition: str
    seller_name: str
    rating: float
    pros: List[str] = []
    cons: List[str] = []

class ProductComparisonResult(BaseModel):
    summary: str
    items: List[ProductComparisonItem]
    verdict: str
