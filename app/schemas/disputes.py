from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class DisputeCreate(BaseModel):
    order_id: int
    reason: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10)

class DisputeResolve(BaseModel):
    status: str = Field(..., description="resolved_buyer, resolved_seller, dismissed")
    resolution: str = Field(..., min_length=5)

class DisputeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    raised_by_id: int
    against_id: int
    reason: str
    description: str
    status: str
    resolution: Optional[str] = None
    resolved_by_id: Optional[int] = None
    created_at: datetime
