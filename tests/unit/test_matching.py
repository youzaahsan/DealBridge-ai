from decimal import Decimal
from app.database.models.buyer_requests import BuyerRequest
from app.database.models.products import Product, Category
from app.database.models.users import User, UserProfile
from app.services.matching_service import (
    calculate_relevance_score,
    calculate_price_score,
    calculate_condition_score,
    calculate_location_score,
    calculate_availability_score
)

def test_relevance_scoring_brand_and_model():
    req = BuyerRequest(
        title="Need iPhone 15 Pro",
        brand="Apple",
        model="iPhone 15 Pro",
        category_id=1,
        max_budget=Decimal("250000"),
        quantity=1
    )
    prod_exact = Product(
        title="Apple iPhone 15 Pro 256GB",
        brand="Apple",
        model="iPhone 15 Pro",
        category_id=1,
        price=Decimal("240000"),
        stock=3
    )
    score, reasons = calculate_relevance_score(req, prod_exact)
    # Matching category (30) + matching brand (35) + exact model (35) = 100
    assert score == Decimal("100")
    assert any("Matching brand" in r for r in reasons)
    assert any("Exact model match" in r for r in reasons)

def test_price_scoring_within_and_exceeding_budget():
    req = BuyerRequest(
        max_budget=Decimal("100000.00"),
        quantity=1
    )
    # Case 1: Within budget
    prod_under = Product(price=Decimal("80000.00"), stock=1)
    score_under, reasons_under = calculate_price_score(req, prod_under)
    assert score_under >= Decimal("85")
    assert any("within budget" in r for r in reasons_under)

    # Case 2: Exceeding budget by > 25%
    prod_over = Product(price=Decimal("140000.00"), stock=1)
    score_over, reasons_over = calculate_price_score(req, prod_over)
    assert score_over <= Decimal("40")
    assert any("exceeds" in r for r in reasons_over)

def test_condition_scoring():
    req = BuyerRequest(condition="new")
    prod_new = Product(condition="new")
    score_new, _ = calculate_condition_score(req, prod_new)
    assert score_new == Decimal("100")

    prod_used = Product(condition="used")
    score_used, _ = calculate_condition_score(req, prod_used)
    assert score_used < Decimal("70")

def test_location_scoring():
    req = BuyerRequest(location="Karachi")
    prod_karachi = Product(location="Karachi")
    score_loc, _ = calculate_location_score(req, prod_karachi)
    assert score_loc == Decimal("100")

    prod_lahore = Product(location="Lahore", delivery_options="Standard courier nationwide")
    score_dlv, _ = calculate_location_score(req, prod_lahore)
    assert score_dlv == Decimal("85")

def test_availability_scoring():
    req = BuyerRequest(quantity=2)
    prod_enough = Product(stock=5)
    score_avail, _ = calculate_availability_score(req, prod_enough)
    assert score_avail == Decimal("100")

    prod_zero = Product(stock=0)
    score_zero, _ = calculate_availability_score(req, prod_zero)
    assert score_zero == Decimal("0")
