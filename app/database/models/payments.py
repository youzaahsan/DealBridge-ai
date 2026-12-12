from sqlalchemy import Column, Integer, String, Text, Numeric, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import PaymentMethod, PaymentStatus

class Payment(Base, TimestampMixin):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="RESTRICT"), unique=True, nullable=False, index=True)
    payer_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)

    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(10), nullable=False, default="PKR")
    payment_method = Column(String(30), nullable=False, default=PaymentMethod.COD.value, index=True)
    status = Column(String(30), nullable=False, default=PaymentStatus.PENDING.value, index=True)

    transaction_reference = Column(String(100), nullable=True, index=True)
    payment_proof_url = Column(String(500), nullable=True)
    idempotency_key = Column(String(64), unique=True, nullable=True, index=True)

    order = relationship("Order", back_populates="payment")
    payer = relationship("User")
    events = relationship("PaymentEvent", back_populates="payment", cascade="all, delete-orphan")

class PaymentEvent(Base, TimestampMixin):
    __tablename__ = "payment_events"

    id = Column(Integer, primary_key=True, index=True)
    payment_id = Column(Integer, ForeignKey("payments.id", ondelete="SET NULL"), nullable=True, index=True)
    event_type = Column(String(100), nullable=False, index=True)
    payload = Column(Text, nullable=False)
    idempotency_key = Column(String(64), unique=True, nullable=True, index=True)

    payment = relationship("Payment", back_populates="events")
