from typing import Optional, List, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc, asc
from app.database.models.products import Product, Category, ProductImage, ProductAttribute
from app.database.models.users import User
from app.schemas.products import ProductCreate, ProductUpdate
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.core.constants import ProductStatus
from app.services.audit_service import log_audit_event

INITIAL_CATEGORIES = [
    ("Smartphones", "smartphones", "Mobile phones, flagships, and budget smartphones"),
    ("Laptops", "laptops", "Ultrabooks, gaming laptops, and business notebooks"),
    ("Tablets", "tablets", "iPads, Android tablets, and drawing tablets"),
    ("Gaming", "gaming", "Consoles, gaming accessories, controllers, and VR"),
    ("Headphones", "headphones", "Wireless earbuds, noise-cancelling headphones, and headsets"),
    ("Smart Watches", "smart-watches", "Fitness bands, smart watches, and wearables"),
    ("Cameras", "cameras", "DSLRs, mirrorless, lenses, and action cameras"),
    ("Computer Accessories", "computer-accessories", "Monitors, keyboards, mice, and storage devices"),
    ("Home Appliances", "home-appliances", "Refrigerators, microwaves, ACs, and small appliances"),
    ("Furniture", "furniture", "Desks, chairs, sofas, and home decor"),
    ("Fashion", "fashion", "Apparel, footwear, and accessories"),
    ("Beauty", "beauty", "Skincare, cosmetics, and grooming"),
    ("Sports", "sports", "Fitness equipment, outdoor gear, and apparel"),
    ("Auto Accessories", "auto-accessories", "Car electronics, tools, and accessories"),
    ("Other", "other", "Miscellaneous and specialty products"),
]

def seed_categories_if_empty(db: Session) -> None:
    """Ensure standard initial categories exist in database without hard-coding business logic."""
    count = db.query(Category).count()
    if count == 0:
        for name, slug, desc_text in INITIAL_CATEGORIES:
            cat = Category(name=name, slug=slug, description=desc_text, is_active=True)
            db.add(cat)
        db.commit()

def seed_demo_products_if_empty(db: Session) -> int:
    """Ensure realistic demo products and sellers exist across marketplace categories."""
    from app.services.demo_seed_service import seed_demo_products_if_empty as _seed_demo
    return _seed_demo(db)

def list_categories(db: Session, active_only: bool = True) -> List[Category]:
    query = db.query(Category)
    if active_only:
        query = query.filter(Category.is_active == True)
    return query.order_by(Category.name.asc()).all()

def create_product(db: Session, seller: User, data: ProductCreate, ip_address: Optional[str] = None) -> Product:
    category = db.query(Category).filter(Category.id == data.category_id).first()
    if not category:
        raise NotFoundException(f"Category ID {data.category_id} not found.")

    if data.price <= Decimal("0"):
        raise BadRequestException("Product price must be greater than zero.")
    if data.private_min_price and data.private_min_price > data.price:
        raise BadRequestException("Private minimum price cannot be higher than the listing price.")

    product = Product(
        seller_id=seller.id,
        category_id=data.category_id,
        title=data.title.strip(),
        description=data.description.strip(),
        brand=data.brand.strip() if data.brand else None,
        model=data.model.strip() if data.model else None,
        sku=data.sku.strip() if data.sku else None,
        price=data.price,
        private_min_price=data.private_min_price,
        stock=data.stock,
        condition=data.condition.lower(),
        warranty=data.warranty.strip() if data.warranty else None,
        location=data.location.strip() if data.location else None,
        delivery_options=data.delivery_options.strip() if data.delivery_options else None,
        status=ProductStatus.ACTIVE.value
    )
    db.add(product)
    db.flush()

    if data.images:
        for img in data.images:
            db.add(ProductImage(product_id=product.id, image_url=img.image_url, is_primary=img.is_primary))

    if data.attributes:
        for attr in data.attributes:
            db.add(ProductAttribute(product_id=product.id, key=attr.key, value=attr.value))

    db.commit()
    db.refresh(product)

    log_audit_event(
        db,
        action="product_created",
        resource_type="product",
        resource_id=str(product.id),
        user_id=seller.id,
        ip_address=ip_address
    )
    return product

def get_product(db: Session, product_id: int) -> Product:
    product = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.images),
        joinedload(Product.attributes),
        joinedload(Product.seller)
    ).filter(Product.id == product_id).first()
    if not product:
        raise NotFoundException(f"Product with ID {product_id} not found.")
    return product

def update_product(db: Session, product_id: int, current_user: User, data: ProductUpdate, ip_address: Optional[str] = None) -> Product:
    product = get_product(db, product_id)
    if product.seller_id != current_user.id and not current_user.is_admin:
        raise ForbiddenException("You can only modify products you own.")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(product, field, val)

    db.commit()
    db.refresh(product)

    log_audit_event(
        db,
        action="product_updated",
        resource_type="product",
        resource_id=str(product.id),
        user_id=current_user.id,
        ip_address=ip_address
    )
    return product

def delete_product(db: Session, product_id: int, current_user: User, ip_address: Optional[str] = None) -> None:
    product = get_product(db, product_id)
    if product.seller_id != current_user.id and not current_user.is_admin:
        raise ForbiddenException("You can only delete products you own.")

    product.status = ProductStatus.ARCHIVED.value
    db.commit()

    log_audit_event(
        db,
        action="product_archived",
        resource_type="product",
        resource_id=str(product.id),
        user_id=current_user.id,
        ip_address=ip_address
    )

def search_products(
    db: Session,
    query: Optional[str] = None,
    category_id: Optional[int] = None,
    brand: Optional[str] = None,
    condition: Optional[str] = None,
    location: Optional[str] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    in_stock_only: bool = True,
    sort_by: str = "newest",
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[Product], int]:
    """Search products using indexed database query with pagination and filters."""
    q = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.images),
        joinedload(Product.attributes),
        joinedload(Product.seller).joinedload(User.profile)
    ).filter(Product.status == ProductStatus.ACTIVE.value)

    if in_stock_only:
        q = q.filter(Product.stock > 0)

    if category_id:
        q = q.filter(Product.category_id == category_id)

    if brand:
        q = q.filter(Product.brand.ilike(f"%{brand.strip()}%"))

    if condition:
        q = q.filter(Product.condition == condition.lower().strip())

    if location:
        q = q.filter(Product.location.ilike(f"%{location.strip()}%"))

    if min_price is not None:
        q = q.filter(Product.price >= min_price)

    if max_price is not None:
        q = q.filter(Product.price <= max_price)

    if query:
        search_pattern = f"%{query.strip()}%"
        q = q.filter(
            or_(
                Product.title.ilike(search_pattern),
                Product.description.ilike(search_pattern),
                Product.brand.ilike(search_pattern),
                Product.model.ilike(search_pattern)
            )
        )

    total_count = q.count()

    if sort_by == "price_asc":
        q = q.order_by(asc(Product.price))
    elif sort_by == "price_desc":
        q = q.order_by(desc(Product.price))
    else:  # newest
        q = q.order_by(desc(Product.created_at))

    offset = (page - 1) * page_size
    products = q.offset(offset).limit(page_size).all()
    return products, total_count
