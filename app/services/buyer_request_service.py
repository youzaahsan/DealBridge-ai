import json
from typing import Optional, List, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session, joinedload
from app.database.models.buyer_requests import BuyerRequest
from app.database.models.products import Category
from app.database.models.users import User
from app.schemas.buyer_requests import BuyerRequestCreate, BuyerRequestUpdate
from app.ai.analyzer import analyze_requirement
from app.core.exceptions import NotFoundException, ForbiddenException
from app.core.constants import BuyerRequestStatus
from app.services.audit_service import log_audit_event

def create_buyer_request(
    db: Session,
    buyer: User,
    data: BuyerRequestCreate,
    auto_analyze: bool = True,
    ip_address: Optional[str] = None
) -> BuyerRequest:
    """Create a new buyer requirement, understanding natural language via AI/rule-based engine."""
    title = data.title
    category_id = data.category_id
    brand = data.brand
    model = data.model
    condition = data.condition
    min_budget = data.min_budget
    max_budget = data.max_budget
    location = data.location
    structured_json = None

    # If key fields are missing, parse them using AI Requirement Analyzer
    if auto_analyze or not max_budget or not title:
        analysis = analyze_requirement(data.original_request)
        if not title:
            title = f"Requirement for {analysis.brand or ''} {analysis.category or 'Product'}".strip()
        if not brand and analysis.brand:
            brand = analysis.brand
        if not model and analysis.model:
            model = analysis.model
        if not condition and analysis.condition:
            condition = analysis.condition
        if not max_budget:
            max_budget = analysis.max_budget
        if not location and analysis.location:
            location = analysis.location
        
        # Resolve category if not specified
        if not category_id and analysis.category:
            cat = db.query(Category).filter(Category.name.ilike(f"%{analysis.category}%")).first()
            if cat:
                category_id = cat.id

        structured_json = analysis.model_dump_json()

    if not max_budget:
        max_budget = Decimal("50000.00")

    buyer_req = BuyerRequest(
        buyer_id=buyer.id,
        category_id=category_id,
        title=title or "Buyer Requirement",
        original_request=data.original_request.strip(),
        brand=brand,
        model=model,
        condition=condition or "new",
        min_budget=min_budget,
        max_budget=max_budget,
        location=location,
        quantity=data.quantity,
        preferences=data.preferences,
        structured_data=structured_json,
        status=BuyerRequestStatus.OPEN.value
    )
    db.add(buyer_req)
    db.commit()
    db.refresh(buyer_req)

    log_audit_event(
        db,
        action="buyer_request_created",
        resource_type="buyer_request",
        resource_id=str(buyer_req.id),
        user_id=buyer.id,
        details={"title": buyer_req.title, "max_budget": str(buyer_req.max_budget)},
        ip_address=ip_address
    )
    return buyer_req

def get_buyer_request(db: Session, request_id: int) -> BuyerRequest:
    req = db.query(BuyerRequest).options(
        joinedload(BuyerRequest.category),
        joinedload(BuyerRequest.buyer),
        joinedload(BuyerRequest.matches),
        joinedload(BuyerRequest.offers)
    ).filter(BuyerRequest.id == request_id).first()
    if not req:
        raise NotFoundException(f"Buyer request #{request_id} not found.")
    return req

def list_buyer_requests(
    db: Session,
    buyer_id: Optional[int] = None,
    status: Optional[str] = None,
    category_id: Optional[int] = None,
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[BuyerRequest], int]:
    q = db.query(BuyerRequest).options(
        joinedload(BuyerRequest.category),
        joinedload(BuyerRequest.buyer)
    )
    if buyer_id:
        q = q.filter(BuyerRequest.buyer_id == buyer_id)
    if status:
        q = q.filter(BuyerRequest.status == status)
    if category_id:
        q = q.filter(BuyerRequest.category_id == category_id)

    total_count = q.count()
    offset = (page - 1) * page_size
    requests = q.order_by(BuyerRequest.created_at.desc()).offset(offset).limit(page_size).all()
    return requests, total_count
