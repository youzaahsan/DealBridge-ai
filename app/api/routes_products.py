from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, Request, Query, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.products import (
    ProductCreate, ProductUpdate, ProductOut, ProductSellerOut,
    CategoryOut
)
from app.services.product_service import (
    create_product, get_product, update_product, delete_product,
    search_products, list_categories
)
from app.core.permissions import get_current_user, get_current_user_optional, require_seller
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(tags=["Products"])

@router.get("/categories", response_model=List[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    return list_categories(db)

@router.get("/products", response_model=List[ProductOut])
def list_products(
    request: Request,
    q: Optional[str] = Query(None, description="Search keyword"),
    category_id: Optional[int] = Query(None),
    brand: Optional[str] = Query(None),
    condition: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    min_price: Optional[Decimal] = Query(None),
    max_price: Optional[Decimal] = Query(None),
    in_stock_only: bool = Query(True),
    sort_by: str = Query("newest"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    # Rate limit anonymous product search (60 requests/minute/IP)
    rate_limiter.check_rate_limit(
        "search",
        ip,
        settings.ANONYMOUS_SEARCH_RATE_LIMIT_MAX,
        settings.ANONYMOUS_SEARCH_RATE_LIMIT_WINDOW
    )
    products, _ = search_products(
        db=db,
        query=q,
        category_id=category_id,
        brand=brand,
        condition=condition,
        location=location,
        min_price=min_price,
        max_price=max_price,
        in_stock_only=in_stock_only,
        sort_by=sort_by,
        page=page,
        page_size=page_size
    )
    return products

@router.post("/products", response_model=ProductSellerOut, status_code=status.HTTP_201_CREATED)
def add_product(
    request: Request,
    prod_data: ProductCreate,
    current_user: User = Depends(require_seller),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit("general_api", str(current_user.id), settings.GENERAL_RATE_LIMIT_MAX, settings.GENERAL_RATE_LIMIT_WINDOW)
    product = create_product(db, current_user, prod_data, ip_address=ip)
    return product

@router.get("/products/{product_id}")
def get_product_details(
    product_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    product = get_product(db, product_id)
    # Check if viewer is owner or admin to decide whether private_min_price is allowed
    is_owner_or_admin = current_user and (current_user.id == product.seller_id or current_user.is_admin)
    if is_owner_or_admin:
        return ProductSellerOut.model_validate(product)
    # Never expose private_min_price to buyers or public!
    return ProductOut.model_validate(product)

@router.patch("/products/{product_id}", response_model=ProductSellerOut)
def modify_product(
    request: Request,
    product_id: int,
    prod_data: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    product = update_product(db, product_id, current_user, prod_data, ip_address=ip)
    return product

@router.delete("/products/{product_id}")
def remove_product(
    request: Request,
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    delete_product(db, product_id, current_user, ip_address=ip)
    return {"message": "Product successfully archived."}
