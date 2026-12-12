from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    is_seller = Column(Boolean, default=True, nullable=False)  # Every user can act as both buyer and seller

    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    products = relationship("Product", back_populates="seller", foreign_keys="Product.seller_id")
    buyer_requests = relationship("BuyerRequest", back_populates="buyer", foreign_keys="BuyerRequest.buyer_id")
    sent_offers = relationship("Offer", back_populates="seller", foreign_keys="Offer.seller_id")
    received_offers = relationship("Offer", back_populates="buyer", foreign_keys="Offer.buyer_id")
    buyer_orders = relationship("Order", back_populates="buyer", foreign_keys="Order.buyer_id")
    seller_orders = relationship("Order", back_populates="seller", foreign_keys="Order.seller_id")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")

class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(50), nullable=True)
    address = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True, index=True)
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(500), nullable=True)

    user = relationship("User", back_populates="profile")
