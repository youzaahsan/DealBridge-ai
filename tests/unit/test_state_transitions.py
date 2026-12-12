import pytest
from app.services.deal_order_service import VALID_ORDER_TRANSITIONS
from app.core.constants import OrderStatus

def test_valid_order_transitions():
    assert OrderStatus.CONFIRMED.value in VALID_ORDER_TRANSITIONS[OrderStatus.PENDING.value]
    assert OrderStatus.PROCESSING.value in VALID_ORDER_TRANSITIONS[OrderStatus.CONFIRMED.value]
    assert OrderStatus.SHIPPED.value in VALID_ORDER_TRANSITIONS[OrderStatus.PROCESSING.value]
    assert OrderStatus.DELIVERED.value in VALID_ORDER_TRANSITIONS[OrderStatus.SHIPPED.value]
    assert OrderStatus.COMPLETED.value in VALID_ORDER_TRANSITIONS[OrderStatus.DELIVERED.value]

def test_terminal_states_have_no_forward_transitions():
    assert len(VALID_ORDER_TRANSITIONS[OrderStatus.COMPLETED.value]) == 0
    assert len(VALID_ORDER_TRANSITIONS[OrderStatus.CANCELLED.value]) == 0
    assert len(VALID_ORDER_TRANSITIONS[OrderStatus.REFUNDED.value]) == 0
