from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import DeliveryStatus

class Delivery(Base, TimestampMixin):
    __tablename__ = "deliveries"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    
    tracking_number = Column(String(100), nullable=True, index=True)
    courier_name = Column(String(100), nullable=True, default="Standard Delivery")
    status = Column(String(30), nullable=False, default=DeliveryStatus.PENDING.value, index=True)
    
    shipping_fee = Column(Numeric(12, 2), nullable=False, default=0)
    shipping_address = Column(Text, nullable=False)
    
    estimated_delivery = Column(DateTime(timezone=True), nullable=True)
    shipped_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)

    order = relationship("Order", back_populates="delivery")
