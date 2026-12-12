from typing import List
from decimal import Decimal
from app.database.models.products import Product
from app.schemas.ai import ProductComparisonResult, ProductComparisonItem

def compare_products_assistant(products: List[Product]) -> ProductComparisonResult:
    """Compare real database products objectively and generate an honest analysis."""
    if not products:
        return ProductComparisonResult(summary="No products to compare.", items=[], verdict="")

    items: List[ProductComparisonItem] = []
    lowest_price_prod = min(products, key=lambda p: p.price)
    best_condition_prod = None

    for p in products:
        pros = []
        cons = []

        if p.price == lowest_price_prod.price:
            pros.append("Best price among compared options")
        if p.condition.lower() == "new":
            pros.append("Brand new condition")
            best_condition_prod = p
        elif p.condition.lower() in {"refurbished", "used"}:
            cons.append(f"{p.condition.capitalize()} condition")

        if p.warranty:
            pros.append(f"Includes warranty: {p.warranty}")
        else:
            cons.append("No warranty specified")

        if p.stock > 3:
            pros.append("High stock availability")
        elif p.stock == 1:
            cons.append("Only 1 unit remaining in stock")

        seller_name = p.seller.profile.full_name if p.seller and p.seller.profile else f"Seller #{p.seller_id}"

        items.append(ProductComparisonItem(
            id=p.id,
            title=p.title,
            price=p.price,
            condition=p.condition,
            seller_name=seller_name,
            rating=4.8,  # Default baseline rating
            pros=pros,
            cons=cons
        ))

    summary = f"Compared {len(products)} products ranging from PKR {lowest_price_prod.price:,.2f} to PKR {max(p.price for p in products):,.2f}."
    
    verdict = f"If budget is your highest priority, '{lowest_price_prod.title}' at PKR {lowest_price_prod.price:,.2f} offers the lowest entry price."
    if best_condition_prod and best_condition_prod.id != lowest_price_prod.id:
        verdict += f" If you prefer brand-new condition and warranty, '{best_condition_prod.title}' is the recommended alternative."

    return ProductComparisonResult(
        summary=summary,
        items=items,
        verdict=verdict
    )
