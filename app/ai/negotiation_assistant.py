from decimal import Decimal
from typing import Optional
from app.schemas.ai import NegotiationAssistOutput

def generate_negotiation_advice(
    offered_price: Decimal,
    listed_price: Decimal,
    buyer_max_budget: Optional[Decimal] = None
) -> NegotiationAssistOutput:
    """Provide smart negotiation recommendations based strictly on deterministic market criteria."""
    # Ensure money calculations use Decimal
    discount_from_list = ((listed_price - offered_price) / listed_price) * 100 if listed_price > 0 else Decimal(0)
    
    # If offered price is within buyer's budget and represents good discount (>= 8%)
    if buyer_max_budget and offered_price <= buyer_max_budget and discount_from_list >= Decimal("8.0"):
        return NegotiationAssistOutput(
            recommended_action="accept",
            recommended_price=offered_price,
            rationale=f"The offered price of PKR {offered_price:,.2f} is well within your budget of PKR {buyer_max_budget:,.2f} and offers a {discount_from_list:.1f}% discount compared to list price.",
            suggested_message="Thank you for the competitive offer. I am satisfied with this price and ready to proceed with the deal."
        )

    # If offered price is slightly above budget or list price
    target_price = offered_price * Decimal("0.93")  # Suggest a reasonable 7% counter
    if buyer_max_budget and target_price > buyer_max_budget:
        target_price = buyer_max_budget

    # Round to clean integer
    target_price = Decimal(str(int(target_price)))

    return NegotiationAssistOutput(
        recommended_action="counter",
        recommended_price=target_price,
        rationale=f"The current offer is PKR {offered_price:,.2f}. Proposing PKR {target_price:,.2f} aligns closer with your budget while remaining realistic for the seller.",
        suggested_message=f"Thank you for your offer. Would you be willing to close the deal at PKR {target_price:,.2f}? If agreed, I can confirm the order immediately."
    )
