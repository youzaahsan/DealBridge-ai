from typing import Optional
from fastapi import APIRouter, Request, Depends, Query, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database.connection import get_db
from app.database.models.products import Product, Category
from app.database.models.buyer_requests import BuyerRequest, MatchResult
from app.database.models.offers import Offer
from app.database.models.deals import Deal
from app.database.models.orders import Order
from app.database.models.users import User
from app.database.models.notifications import Notification
from app.core.permissions import get_current_user_optional, get_current_user
from app.services.product_service import search_products, list_categories
from app.services.admin_service import get_marketplace_analytics
from app.core.constants import ProductStatus

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


def get_active_category_counts(db: Session) -> dict[int, int]:
    """Return real active-listing counts keyed by category ID for web views."""
    rows = (
        db.query(Category.id, func.count(Product.id))
        .outerjoin(
            Product,
            (Product.category_id == Category.id)
            & (Product.status == ProductStatus.ACTIVE.value),
        )
        .group_by(Category.id)
        .all()
    )
    return {category_id: count for category_id, count in rows}


CATEGORY_ICONS = {
    "smartphones": "phone",
    "laptops": "laptop",
    "tablets": "tablet",
    "gaming": "gamepad",
    "headphones": "headphones",
    "smart-watches": "watch",
    "cameras": "camera",
    "computer-accessories": "desktop",
    "home-appliances": "home",
    "furniture": "chair",
    "fashion": "bag",
    "beauty": "sparkles",
    "sports": "sport",
    "auto-accessories": "car",
}

@router.get("/", response_class=HTMLResponse)
def home_page(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    categories = list_categories(db)
    featured_products, _ = search_products(db, page_size=8)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "user": current_user,
            "categories": categories,
            "category_counts": get_active_category_counts(db),
            "category_icons": CATEGORY_ICONS,
            "products": featured_products
        }
    )

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, current_user: Optional[User] = Depends(get_current_user_optional)):
    if current_user:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    return templates.TemplateResponse(request, "login.html", {"user": None})

@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, current_user: Optional[User] = Depends(get_current_user_optional)):
    if current_user:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    return templates.TemplateResponse(request, "register.html", {"user": None})

@router.get("/search-page", response_class=HTMLResponse)
def search_page(
    request: Request,
    q: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    products, total = search_products(db, query=q, category_id=category_id, page_size=48)
    categories = list_categories(db)
    return templates.TemplateResponse(
        request,
        "search.html",
        {
            "user": current_user,
            "products": products,
            "categories": categories,
            "category_counts": get_active_category_counts(db),
            "category_icons": CATEGORY_ICONS,
            "query": q or "",
            "total": total,
            "selected_category_id": category_id
        }
    )

@router.get("/products-page/{product_id}", response_class=HTMLResponse)
def product_detail_page(
    request: Request,
    product_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return RedirectResponse(url="/search-page")
    return templates.TemplateResponse(
        request,
        "product_detail.html",
        {"user": current_user, "product": product}
    )

@router.get("/dashboard", response_class=HTMLResponse)
def user_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    role: Optional[str] = Query(None),
    tab: Optional[str] = Query("overview"),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    # Real inventory listings for seller
    user_products = db.query(Product).filter(Product.seller_id == current_user.id).order_by(Product.created_at.desc()).all()
    # Real requirements posted by user
    buyer_requests = db.query(BuyerRequest).filter(BuyerRequest.buyer_id == current_user.id).order_by(BuyerRequest.created_at.desc()).all()

    # Determine active role view: default to 'seller' if user has products and no requests, else 'buyer'
    active_role = role
    if not active_role or active_role not in ["buyer", "seller"]:
        active_role = "seller" if (len(user_products) > 0 and len(buyer_requests) == 0) else "buyer"

    # Buyer specific data
    buyer_deals = db.query(Deal).filter(Deal.buyer_id == current_user.id).order_by(Deal.created_at.desc()).all()
    buyer_orders = db.query(Order).filter(Order.buyer_id == current_user.id).order_by(Order.created_at.desc()).all()
    received_offers = db.query(Offer).filter(Offer.buyer_id == current_user.id).order_by(Offer.created_at.desc()).all()
    recommended_products = db.query(Product).filter(
        Product.status == ProductStatus.ACTIVE.value,
        Product.seller_id != current_user.id
    ).order_by(Product.created_at.desc()).limit(6).all()

    # Seller specific data
    seller_offers = db.query(Offer).filter(Offer.seller_id == current_user.id).order_by(Offer.created_at.desc()).all()
    seller_deals = db.query(Deal).filter(Deal.seller_id == current_user.id).order_by(Deal.created_at.desc()).all()
    seller_orders = db.query(Order).filter(Order.seller_id == current_user.id).order_by(Order.created_at.desc()).all()
    open_requests = db.query(BuyerRequest).filter(BuyerRequest.buyer_id != current_user.id).order_by(BuyerRequest.created_at.desc()).limit(8).all()

    # Notifications
    notifications = db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(15).all()
    unread_notifications_count = sum(1 for n in notifications if not n.is_read)

    # Real calculated statistics
    stats = {
        "products_count": len(user_products),
        "deals_count": len(buyer_deals) if active_role == "buyer" else len(seller_deals),
        "total_deals_count": len(buyer_deals) + len(seller_deals),
        "offers_count": len(received_offers) if active_role == "buyer" else len(seller_offers),
        "orders_count": len(buyer_orders) if active_role == "buyer" else len(seller_orders),
        "total_orders_count": len(buyer_orders) + len(seller_orders),
        "requirements_count": len(buyer_requests),
        "open_requirements_count": len(open_requests),
        "unread_notifications_count": unread_notifications_count
    }

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "user": current_user,
            "active_role": active_role,
            "active_tab": tab or "overview",
            "stats": stats,
            "products": user_products,
            "buyer_requests": buyer_requests,
            "buyer_deals": buyer_deals,
            "buyer_orders": buyer_orders,
            "received_offers": received_offers,
            "recommended_products": recommended_products,
            "seller_offers": seller_offers,
            "seller_deals": seller_deals,
            "seller_orders": seller_orders,
            "open_requests": open_requests,
            "notifications": notifications
        }
    )

@router.get("/buyer/dashboard", response_class=HTMLResponse)
def buyer_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    requests = db.query(BuyerRequest).filter(BuyerRequest.buyer_id == current_user.id).order_by(BuyerRequest.created_at.desc()).all()
    deals = db.query(Deal).filter(Deal.buyer_id == current_user.id).order_by(Deal.created_at.desc()).all()
    orders = db.query(Order).filter(Order.buyer_id == current_user.id).order_by(Order.created_at.desc()).all()
    return templates.TemplateResponse(
        request,
        "buyer_dashboard.html",
        {"user": current_user, "requests": requests, "deals": deals, "orders": orders}
    )

@router.get("/buyer/create-request", response_class=HTMLResponse)
def create_request_page(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    categories = list_categories(db)
    return templates.TemplateResponse(
        request,
        "create_request.html",
        {"user": current_user, "categories": categories}
    )

@router.get("/seller/dashboard", response_class=HTMLResponse)
def seller_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    products = db.query(Product).filter(Product.seller_id == current_user.id).all()
    offers = db.query(Offer).filter(Offer.seller_id == current_user.id).all()
    orders = db.query(Order).filter(Order.seller_id == current_user.id).all()
    open_requests = db.query(BuyerRequest).filter(BuyerRequest.buyer_id != current_user.id).order_by(BuyerRequest.created_at.desc()).limit(10).all()
    return templates.TemplateResponse(
        request,
        "seller_dashboard.html",
        {
            "user": current_user,
            "products": products,
            "offers": offers,
            "orders": orders,
            "open_requests": open_requests
        }
    )

@router.get("/seller/add-product", response_class=HTMLResponse)
def add_product_page(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    categories = list_categories(db)
    return templates.TemplateResponse(request, "add_product.html", {"user": current_user, "categories": categories})

@router.get("/offers-page/{offer_id}", response_class=HTMLResponse)
def offer_negotiation_page(
    request: Request,
    offer_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse(request, "negotiation.html", {"user": current_user, "offer": offer})

@router.get("/deals-page/{deal_id}", response_class=HTMLResponse)
def deal_detail_page(
    request: Request,
    deal_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse(request, "deal_detail.html", {"user": current_user, "deal": deal})

@router.get("/orders-page/{order_id}", response_class=HTMLResponse)
def order_detail_page(
    request: Request,
    order_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user:
        return RedirectResponse(url="/login")
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse(request, "order_detail.html", {"user": current_user, "order": order})

@router.get("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    if not current_user or not current_user.is_admin:
        return RedirectResponse(url="/login")
    analytics = get_marketplace_analytics(db)
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(10).all()
    recent_orders = db.query(Order).order_by(Order.created_at.desc()).limit(10).all()
    return templates.TemplateResponse(
        request,
        "admin_dashboard.html",
        {
            "user": current_user,
            "analytics": analytics,
            "recent_users": recent_users,
            "recent_orders": recent_orders
        }
    )
