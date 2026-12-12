from decimal import Decimal
from app.core.config import settings

def test_exact_commission_calculation():
    gross_amount = Decimal("100000.00")
    commission_rate = settings.MARKETPLACE_COMMISSION_RATE  # Decimal("0.03")

    commission_amount = round(gross_amount * commission_rate, 2)
    seller_payout = gross_amount - commission_amount

    assert commission_amount == Decimal("3000.00")
    assert seller_payout == Decimal("97000.00")
    assert isinstance(commission_amount, Decimal)
    assert isinstance(seller_payout, Decimal)

def test_fractional_commission_rounding():
    # Price PKR 249,999.50 with 3% rate: 249999.50 * 0.03 = 7499.985
    gross = Decimal("249999.50")
    comm = round(gross * Decimal("0.03"), 2)
    assert comm == Decimal("7499.98")
    seller_payout = gross - comm
    assert seller_payout == Decimal("242499.52")
