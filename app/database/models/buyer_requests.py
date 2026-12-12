from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import BuyerRequestStatus

class BuyerRequest(Base, TimestampMixin):
    __tablename__ = "buyer_requests"

    id = Column(Integer, primary_key=True, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)

    title = Column(String(255), nullable=False)
    original_request = Column(Text, nullable=False)
    brand = Column(String(100), nullable=True, index=True)
    model = Column(String(100), nullable=True, index=True)
    condition = Column(String(30), nullable=True)

    min_budget = Column(Numeric(12, 2), nullable=True)
    max_budget = Column(Numeric(12, 2), nullable=False, index=True)
    location = Column(String(100), nullable=True, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    deadline = Column(DateTime(timezone=True), nullable=True)
    
    preferences = Column(Text, nullable=True)
    structured_data = Column(Text, nullable=True)  # JSON-encoded structured requirement attributes
    status = Column(String(30), nullable=False, default=BuyerRequestStatus.OPEN.value, index=True)

    # Relationships
    buyer = relationship("User", back_populates="buyer_requests", foreign_keys=[buyer_id])
    category = relationship("Category", back_populates="buyer_requests")
    matches = relationship("MatchResult", back_populates="buyer_request", cascade="all, delete-orphan")
    offers = relationship("Offer", back_populates="buyer_request", cascade="all, delete-orphan")
    deals = relationship("Deal", back_populates="buyer_request")

class MatchResult(Base, TimestampMixin):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)
    buyer_request_id = Column(Integer, ForeignKey("buyer_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    total_score = Column(Numeric(5, 2), nullable=False, index=True)
    relevance_score = Column(Numeric(5, 2), nullable=False, default=0)
    price_score = Column(Numeric(5, 2), nullable=False, default=0)
    seller_trust_score = Column(Numeric(5, 2), nullable=False, default=0)
    condition_score = Column(Numeric(5, 2), nullable=False, default=0)
    location_score = Column(Numeric(5, 2), nullable=False, default=0)
    availability_score = Column(Numeric(5, 2), nullable=False, default=0)

    match_reasons = Column(Text, nullable=False)

    # Relationships
    buyer_request = relationship("BuyerRequest", back_populates="matches")
    product = relationship("Product", back_populates="matches")
    seller = relationship("User")
