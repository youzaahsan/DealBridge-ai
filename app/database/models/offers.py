from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import OfferStatus

class Offer(Base, TimestampMixin):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    buyer_request_id = Column(Integer, ForeignKey("buyer_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    offered_price = Column(Numeric(12, 2), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    delivery_cost = Column(Numeric(12, 2), nullable=False, default=0)
    valid_until = Column(DateTime(timezone=True), nullable=True)
    message = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default=OfferStatus.PENDING.value, index=True)

    # Relationships
    buyer_request = relationship("BuyerRequest", back_populates="offers")
    product = relationship("Product", back_populates="offers")
    seller = relationship("User", foreign_keys=[seller_id], back_populates="sent_offers")
    buyer = relationship("User", foreign_keys=[buyer_id], back_populates="received_offers")
    history = relationship("OfferHistory", back_populates="offer", cascade="all, delete-orphan", order_by="OfferHistory.created_at.asc()")
    negotiation_messages = relationship("NegotiationMessage", back_populates="offer", cascade="all, delete-orphan", order_by="NegotiationMessage.created_at.asc()")
    deal = relationship("Deal", back_populates="offer", uselist=False)

class OfferHistory(Base, TimestampMixin):
    __tablename__ = "offer_history"

    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    action = Column(String(50), nullable=False)  # "created", "countered", "accepted", "rejected", "withdrawn"
    offered_price = Column(Numeric(12, 2), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    delivery_cost = Column(Numeric(12, 2), nullable=False, default=0)
    message = Column(Text, nullable=True)

    offer = relationship("Offer", back_populates="history")
    actor = relationship("User")

class NegotiationMessage(Base, TimestampMixin):
    __tablename__ = "negotiation_messages"

    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    message = Column(Text, nullable=False)
    proposed_price = Column(Numeric(12, 2), nullable=True)

    offer = relationship("Offer", back_populates="negotiation_messages")
    sender = relationship("User")
