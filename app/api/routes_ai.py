from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.database.models.offers import Offer
from app.database.models.products import Product
from app.schemas.ai import (
    RequirementAnalysisInput, RequirementAnalysisResult,
    NegotiationAssistInput, NegotiationAssistOutput,
    ProductComparisonInput, ProductComparisonResult
)
from app.ai.analyzer import analyze_requirement
from app.ai.negotiation_assistant import generate_negotiation_advice
from app.ai.comparison_assistant import compare_products_assistant
from app.core.permissions import get_current_user
from app.core.exceptions import NotFoundException
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(prefix="/ai", tags=["AI Assistants"])

@router.post("/analyze-requirement", response_model=RequirementAnalysisResult)
def parse_natural_language_requirement(
    request: Request,
    input_data: RequirementAnalysisInput,
    current_user: User = Depends(get_current_user)
):
    # Rate limit AI endpoints (10 requests/minute/authenticated user)
    rate_limiter.check_rate_limit(
        "ai",
        str(current_user.id),
        settings.AI_RATE_LIMIT_MAX,
        settings.AI_RATE_LIMIT_WINDOW
    )
    return analyze_requirement(input_data.text)

@router.post("/negotiate-assistant", response_model=NegotiationAssistOutput)
def get_negotiation_assistance(
    request: Request,
    input_data: NegotiationAssistInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rate_limiter.check_rate_limit(
        "ai",
        str(current_user.id),
        settings.AI_RATE_LIMIT_MAX,
        settings.AI_RATE_LIMIT_WINDOW
    )
    offer = db.query(Offer).filter(Offer.id == input_data.offer_id).first()
    if not offer:
        raise NotFoundException(f"Offer #{input_data.offer_id} not found.")

    listed_price = offer.product.price if offer.product else offer.offered_price
    buyer_budget = offer.buyer_request.max_budget if offer.buyer_request else None

    return generate_negotiation_advice(
        offered_price=offer.offered_price,
        listed_price=listed_price,
        buyer_max_budget=buyer_budget
    )

@router.post("/compare-products", response_model=ProductComparisonResult)
def compare_products(
    request: Request,
    input_data: ProductComparisonInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rate_limiter.check_rate_limit(
        "ai",
        str(current_user.id),
        settings.AI_RATE_LIMIT_MAX,
        settings.AI_RATE_LIMIT_WINDOW
    )
    products = db.query(Product).filter(Product.id.in_(input_data.product_ids)).all()
    return compare_products_assistant(products)
