"""Pricing tests. R-P1..R-P7 are defined in the report's traceability table."""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# R-P1: negative subtotals raise ValueError; zero is valid (BVA: -1, 0, 1)
@pytest.mark.parametrize('subtotal', [-10000, -1])
def test_discount_rejects_negative_subtotal(subtotal):
    with pytest.raises(ValueError):
        discount_rate(subtotal, False, False)


@pytest.mark.parametrize('subtotal', [-10000, -1])
def test_shipping_rejects_negative_subtotal(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, False, False)


def test_total_rejects_negative_subtotal():
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


@pytest.mark.parametrize('subtotal', [0, 1])
def test_zero_and_one_are_valid_subtotals(subtotal):
    assert discount_rate(subtotal, False, False) == 0
    assert shipping_fee(subtotal, False, False) == 1000


# R-P2, R-P3: discount decision table (T = subtotal >= 10000)
@pytest.mark.parametrize('subtotal, premium, coupon, expected', [
    (10000, True, True, 15),
    (10000, True, False, 15),
    (9999, True, True, 10),
    (9999, True, False, 10),
    (10000, False, True, 5),
    (10000, False, False, 0),
    (9999, False, True, 5),
    (9999, False, False, 0),
])
def test_discount_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# R-P2: boundary and representative values around 10000
@pytest.mark.parametrize('subtotal, expected', [
    (0, 10), (9999, 10), (10000, 15), (10001, 15), (50000, 15),
])
def test_premium_discount_boundaries(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


# R-P4, R-P5: shipping decision table (S = subtotal >= 15000)
@pytest.mark.parametrize('subtotal, premium, express, expected', [
    (15000, True, True, 0),
    (15000, True, False, 0),
    (15000, False, True, 0),
    (15000, False, False, 0),
    (14999, True, True, 500),
    (14999, True, False, 500),
    (14999, False, True, 1500),
    (14999, False, False, 1000),
])
def test_shipping_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# R-P4: boundary values around 15000
@pytest.mark.parametrize('subtotal, expected', [
    (14999, 1000), (15000, 0), (15001, 0),
])
def test_free_shipping_boundaries(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


# R-P6, R-P7: total formula, rounding down, shipping uses original subtotal
@pytest.mark.parametrize('subtotal, premium, coupon, express, expected', [
    (0, False, False, False, 1000),       # zero subtotal
    (999, False, True, False, 1950),      # 5% = 49.95 -> 49
    (1009, True, False, False, 1409),     # 10% = 100.9 -> 100
    (10000, True, False, False, 9000),    # 15% at threshold, +500
    (10000, False, True, True, 11000),    # coupon + express
    (15000, False, True, True, 14250),    # free although 14250 < 15000
    (15000, True, True, False, 12750),    # premium, no stacking
])
def test_order_total(subtotal, premium, coupon, express, expected):
    result = order_total(subtotal, premium, coupon, express)
    assert result == expected
    assert isinstance(result, int)
