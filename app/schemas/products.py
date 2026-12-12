from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: str = Field(..., min_length=2, max_length=120)
    description: Optional[str] = None
    is_active: bool = True

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

class ProductAttributeBase(BaseModel):
    key: str
    value: str

class ProductAttributeCreate(ProductAttributeBase):
    pass

class ProductAttributeOut(ProductAttributeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int

class ProductImageBase(BaseModel):
    image_url: str
    is_primary: bool = False

class ProductImageCreate(ProductImageBase):
    pass

class ProductImageOut(ProductImageBase):
    model_config = ConfigDict(from_attributes=True)
    id: int

class ProductCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=5)
    category_id: int
    brand: Optional[str] = None
    model: Optional[str] = None
    sku: Optional[str] = None
    price: Decimal = Field(..., gt=0)
    private_min_price: Optional[Decimal] = Field(None, gt=0, description="Internal seller minimum negotiable price")
    stock: int = Field(default=1, ge=0)
    condition: str = Field(default="new")
    warranty: Optional[str] = None
    location: Optional[str] = None
    delivery_options: Optional[str] = None
    attributes: Optional[List[ProductAttributeCreate]] = None
    images: Optional[List[ProductImageCreate]] = None

class ProductUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    sku: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0)
    private_min_price: Optional[Decimal] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    condition: Optional[str] = None
    warranty: Optional[str] = None
    location: Optional[str] = None
    delivery_options: Optional[str] = None
    status: Optional[str] = None

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    seller_id: int
    category_id: int
    title: str
    description: str
    brand: Optional[str] = None
    model: Optional[str] = None
    sku: Optional[str] = None
    price: float
    stock: int
    condition: str
    warranty: Optional[str] = None
    location: Optional[str] = None
    delivery_options: Optional[str] = None
    status: str
    created_at: datetime
    category: Optional[CategoryOut] = None
    images: List[ProductImageOut] = []
    attributes: List[ProductAttributeOut] = []

class ProductSellerOut(ProductOut):
    model_config = ConfigDict(from_attributes=True)
    private_min_price: Optional[Decimal] = None
