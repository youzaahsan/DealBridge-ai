from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.connection import Base
from app.database.models.base import TimestampMixin
from app.core.constants import ProductCondition, ProductStatus

class Category(Base, TimestampMixin):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    products = relationship("Product", back_populates="category")
    buyer_requests = relationship("BuyerRequest", back_populates="category")

class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True)

    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    brand = Column(String(100), nullable=True, index=True)
    model = Column(String(100), nullable=True, index=True)
    sku = Column(String(64), nullable=True, index=True)

    price = Column(Numeric(12, 2), nullable=False, index=True)
    # CRITICAL: private_min_price is an internal business field that must NEVER be leaked to buyers or public search
    private_min_price = Column(Numeric(12, 2), nullable=True)

    stock = Column(Integer, nullable=False, default=1)
    condition = Column(String(30), nullable=False, default=ProductCondition.NEW.value, index=True)
    warranty = Column(String(100), nullable=True)
    location = Column(String(100), nullable=True, index=True)
    delivery_options = Column(String(255), nullable=True)
    status = Column(String(30), nullable=False, default=ProductStatus.ACTIVE.value, index=True)

    # Relationships
    seller = relationship("User", back_populates="products")
    category = relationship("Category", back_populates="products")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    attributes = relationship("ProductAttribute", back_populates="product", cascade="all, delete-orphan")
    matches = relationship("MatchResult", back_populates="product", cascade="all, delete-orphan")
    offers = relationship("Offer", back_populates="product")

    __table_args__ = (
        Index("idx_product_search", "status", "category_id", "price"),
    )

class ProductImage(Base, TimestampMixin):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    image_url = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)

    product = relationship("Product", back_populates="images")

class ProductAttribute(Base):
    __tablename__ = "product_attributes"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(100), nullable=False, index=True)
    value = Column(String(255), nullable=False)

    product = relationship("Product", back_populates="attributes")
