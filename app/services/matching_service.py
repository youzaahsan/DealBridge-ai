from decimal import Decimal
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session, joinedload
from app.database.models.buyer_requests import BuyerRequest, MatchResult
from app.database.models.products import Product
from app.schemas.matching import MatchingWeights
from app.core.constants import (
    DEFAULT_WEIGHT_RELEVANCE,
    DEFAULT_WEIGHT_PRICE,
    DEFAULT_WEIGHT_SELLER_TRUST,
    DEFAULT_WEIGHT_CONDITION,
    DEFAULT_WEIGHT_LOCATION,
    DEFAULT_WEIGHT_AVAILABILITY,
    ProductStatus
)
from app.core.logging import logger

def calculate_relevance_score(req: BuyerRequest, prod: Product) -> Tuple[Decimal, List[str]]:
    score = Decimal("0")
    reasons = []

    # Category match
    if req.category_id and prod.category_id == req.category_id:
        score += Decimal("30")
        reasons.append("Matching category")

    # Brand match
    if req.brand and prod.brand and req.brand.lower() == prod.brand.lower():
        score += Decimal("35")
        reasons.append(f"Matching brand ({prod.brand})")
    elif req.brand and req.brand.lower() in prod.title.lower():
        score += Decimal("25")
        reasons.append(f"Brand found in title")

    # Model / keyword match
    if req.model and prod.model and req.model.lower() in prod.model.lower():
        score += Decimal("35")
        reasons.append(f"Exact model match ({prod.model})")
    elif req.model and req.model.lower() in prod.title.lower():
        score += Decimal("25")
        reasons.append("Model mentioned in product title")
    else:
        # General title word overlap
        req_words = set(w.lower() for w in req.title.split() if len(w) > 3)
        prod_words = set(w.lower() for w in prod.title.split() if len(w) > 3)
        common = req_words.intersection(prod_words)
        if common:
            score += Decimal(min(30, len(common) * 10))
            reasons.append(f"Matching keywords: {', '.join(common)}")

    final_score = min(Decimal("100"), max(Decimal("0"), score))
    return final_score, reasons

def calculate_price_score(req: BuyerRequest, prod: Product) -> Tuple[Decimal, List[str]]:
    reasons = []
    if prod.price <= req.max_budget:
        ratio = (req.max_budget - prod.price) / req.max_budget if req.max_budget > 0 else Decimal(0)
        # Perfectly within budget
        score = Decimal("85") + min(Decimal("15"), ratio * Decimal("30"))
        reasons.append(f"Price (PKR {prod.price:,.2f}) is within budget (PKR {req.max_budget:,.2f})")
    else:
        # Over budget: penalize proportionally
        excess_ratio = (prod.price - req.max_budget) / req.max_budget
        if excess_ratio <= Decimal("0.10"):  # Within 10%
            score = Decimal("70")
            reasons.append(f"Price is slightly above budget by {excess_ratio*100:.1f}%")
        elif excess_ratio <= Decimal("0.25"):
            score = Decimal("40")
            reasons.append(f"Price exceeds budget by {excess_ratio*100:.1f}%")
        else:
            score = Decimal("10")
            reasons.append("Price significantly exceeds specified budget")

    return min(Decimal("100"), max(Decimal("0"), score)), reasons

def calculate_seller_trust_score(prod: Product) -> Tuple[Decimal, List[str]]:
    score = Decimal("85")  # Baseline trust
    reasons = ["Verified marketplace seller"]
    if prod.seller and prod.seller.is_verified:
        score += Decimal("10")
    if prod.seller and len(prod.seller.products) > 2:
        score += Decimal("5")
        reasons.append("Experienced seller with active inventory")
    return min(Decimal("100"), score), reasons

def calculate_condition_score(req: BuyerRequest, prod: Product) -> Tuple[Decimal, List[str]]:
    reasons = []
    req_cond = (req.condition or "new").lower()
    prod_cond = (prod.condition or "new").lower()

    if req_cond == prod_cond:
        score = Decimal("100")
        reasons.append(f"Exact condition match ({prod.condition})")
    elif req_cond == "used" and prod_cond == "new":
        score = Decimal("95")  # Buyer asked for used, got better (new)
        reasons.append("Better condition than requested (Brand New)")
    elif req_cond == "new" and prod_cond in {"refurbished", "open_box"}:
        score = Decimal("60")
        reasons.append(f"Alternative condition ({prod.condition})")
    else:
        score = Decimal("40")
        reasons.append(f"Condition difference: requested {req_cond}, available {prod_cond}")

    return score, reasons

def calculate_location_score(req: BuyerRequest, prod: Product) -> Tuple[Decimal, List[str]]:
    reasons = []
    if not req.location:
        return Decimal("90"), ["No specific location requirement"]

    req_loc = req.location.lower().strip()
    prod_loc = (prod.location or "").lower().strip()

    if req_loc in prod_loc or prod_loc in req_loc:
        score = Decimal("100")
        reasons.append(f"Same city / location ({prod.location})")
    elif prod.delivery_options and ("nationwide" in prod.delivery_options.lower() or "courier" in prod.delivery_options.lower()):
        score = Decimal("85")
        reasons.append(f"Seller offers nationwide delivery to {req.location}")
    else:
        score = Decimal("65")
        reasons.append(f"Standard shipping available from {prod.location or 'Seller'}")

    return score, reasons

def calculate_availability_score(req: BuyerRequest, prod: Product) -> Tuple[Decimal, List[str]]:
    if prod.stock >= req.quantity:
        return Decimal("100"), [f"In stock ({prod.stock} available, {req.quantity} requested)"]
    elif prod.stock > 0:
        return Decimal("50"), [f"Partial stock ({prod.stock} available)"]
    else:
        return Decimal("0"), ["Currently out of stock"]

def run_deterministic_matching(
    db: Session,
    buyer_request: BuyerRequest,
    custom_weights: Optional[MatchingWeights] = None,
    min_match_threshold: Decimal = Decimal("40.0")
) -> List[MatchResult]:
    """
    Run the authoritative deterministic matching engine against all active products.
    Weights:
      Relevance: 35%
      Price: 25%
      Seller Trust: 15%
      Condition: 10%
      Location/Delivery: 10%
      Availability: 5%
    """
    w_rel = custom_weights.relevance if custom_weights else DEFAULT_WEIGHT_RELEVANCE
    w_prc = custom_weights.price if custom_weights else DEFAULT_WEIGHT_PRICE
    w_tru = custom_weights.seller_trust if custom_weights else DEFAULT_WEIGHT_SELLER_TRUST
    w_cnd = custom_weights.condition if custom_weights else DEFAULT_WEIGHT_CONDITION
    w_loc = custom_weights.location if custom_weights else DEFAULT_WEIGHT_LOCATION
    w_avb = custom_weights.availability if custom_weights else DEFAULT_WEIGHT_AVAILABILITY

    # Query active products excluding products owned by the buyer themselves
    products = db.query(Product).options(
        joinedload(Product.seller),
        joinedload(Product.category)
    ).filter(
        Product.status == ProductStatus.ACTIVE.value,
        Product.seller_id != buyer_request.buyer_id
    ).all()

    # Clear existing matches for this request to recalculate fresh matches
    db.query(MatchResult).filter(MatchResult.buyer_request_id == buyer_request.id).delete()

    created_matches: List[MatchResult] = []

    for prod in products:
        rel_score, rel_reasons = calculate_relevance_score(buyer_request, prod)
        prc_score, prc_reasons = calculate_price_score(buyer_request, prod)
        tru_score, tru_reasons = calculate_seller_trust_score(prod)
        cnd_score, cnd_reasons = calculate_condition_score(buyer_request, prod)
        loc_score, loc_reasons = calculate_location_score(buyer_request, prod)
        avb_score, avb_reasons = calculate_availability_score(buyer_request, prod)

        # Weighted calculation
        total_score = (
            (rel_score * w_rel) +
            (prc_score * w_prc) +
            (tru_score * w_tru) +
            (cnd_score * w_cnd) +
            (loc_score * w_loc) +
            (avb_score * w_avb)
        )
        total_score = round(total_score, 2)

        if total_score >= min_match_threshold:
            combined_reasons = rel_reasons + prc_reasons + tru_reasons + cnd_reasons + loc_reasons + avb_reasons
            match_explanation = " | ".join(combined_reasons)

            match_entry = MatchResult(
                buyer_request_id=buyer_request.id,
                product_id=prod.id,
                seller_id=prod.seller_id,
                total_score=total_score,
                relevance_score=rel_score,
                price_score=prc_score,
                seller_trust_score=tru_score,
                condition_score=cnd_score,
                location_score=loc_score,
                availability_score=avb_score,
                match_reasons=match_explanation
            )
            db.add(match_entry)
            created_matches.append(match_entry)

    db.commit()
    # Return sorted by total_score descending
    created_matches.sort(key=lambda m: m.total_score, reverse=True)
    return created_matches
