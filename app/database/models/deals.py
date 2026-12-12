from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import DealStatus

class Deal(Base, TimestampMixin):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id", ondelete="RESTRICT"), unique=True, nullable=False, index=True)
    buyer_request_id = Column(Integer, ForeignKey("buyer_requests.id", ondelete="RESTRICT"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)

    # Immutable Snapshot Fields
    product_title = Column(String(255), nullable=False)
    product_sku = Column(String(64), nullable=True)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(12, 2), nullable=False)
    delivery_cost = Column(Numeric(12, 2), nullable=False, default=0)
    discount = Column(Numeric(12, 2), nullable=False, default=0)
    
    # Financial snapshot (Numeric, never float)
    commission_rate = Column(Numeric(5, 4), nullable=False)   # e.g. 0.0300
    commission_amount = Column(Numeric(12, 2), nullable=False) # e.g. 3000.00
    total_amount = Column(Numeric(12, 2), nullable=False)      # Gross transaction value
    seller_payout_amount = Column(Numeric(12, 2), nullable=False) # Gross - Commission
    currency = Column(String(10), nullable=False, default="PKR")

    status = Column(String(30), nullable=False, default=DealStatus.ACTIVE.value, index=True)

    # Relationships
    offer = relationship("Offer", back_populates="deal")
    buyer_request = relationship("BuyerRequest", back_populates="deals")
    product = relationship("Product")
    seller = relationship("User", foreign_keys=[seller_id])
    buyer = relationship("User", foreign_keys=[buyer_id])
    order = relationship("Order", back_populates="deal", uselist=False)
    commission = relationship("Commission", back_populates="deal", uselist=False)
