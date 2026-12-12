"""Inventory and lifecycle tests. R-O1..R-O7 are defined in the report."""
import copy

import pytest


def snapshot(shop):
    return copy.deepcopy((shop.stock, shop.orders))


# R-O1, R-O3: valid quantity partitions and boundaries (stock of A is 5)
@pytest.mark.parametrize('quantity', [1, 4, 5])
def test_valid_quantity_is_accepted(shop, quantity):
    shop.place('O1', 'A', quantity, 2000)
    assert shop.stock == {'A': 5 - quantity, 'B': 3}
    assert shop.orders['O1']['status'] == 'PLACED'


# R-O1: smallest valid unit price
def test_unit_price_of_one_is_accepted(shop):
    assert shop.place('O1', 'A', 1, 1) == 1001


# R-O3: stored record and returned total
def test_place_stores_order_with_total(shop):
    total = shop.place('O1', 'A', 2, 6000, premium=True)
    assert total == 10700  # 12000 - 1800 + 500
    assert shop.orders == {'O1': {'sku': 'A', 'quantity': 2,
                                  'total': 10700, 'status': 'PLACED'}}


# R-O3: each flag is forwarded to the pricing rules (subtotal 2000)
@pytest.mark.parametrize('flags, expected', [
    ({'premium': True}, 2300),
    ({'coupon': True}, 2900),
    ({'express': True}, 3500),
])
def test_place_forwards_flags(shop, flags, expected):
    assert shop.place('O1', 'A', 1, 2000, **flags) == expected


# R-O1, R-O2: invalid orders raise and change nothing
@pytest.mark.parametrize('sku, quantity, unit_price', [
    ('Z', 1, 100),    # unknown SKU
    ('A', 0, 100),    # zero quantity
    ('A', -1, 100),   # negative quantity
    ('A', 1, 0),      # zero price
    ('A', 1, -1),     # negative price
    ('A', 6, 100),    # stock + 1
    ('A', 100, 100),  # far above stock
])
def test_invalid_order_changes_nothing(shop, sku, quantity, unit_price):
    shop.place('OLD', 'B', 1, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_duplicate_order_id_changes_nothing(shop):
    shop.place('O1', 'A', 1, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'B', 1, 100)
    assert snapshot(shop) == before


def test_no_order_possible_with_zero_stock(shop):
    shop.place('O1', 'B', 3, 100)
    with pytest.raises(ValueError):
        shop.place('O2', 'B', 1, 100)
    assert shop.stock['B'] == 0
    assert 'O2' not in shop.orders


# R-O4, R-O5: valid transitions from PLACED
def test_ship_placed_order(shop):
    shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_cancel_placed_order_restores_stock(shop):
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock == {'A': 5, 'B': 3}


# R-O6: SHIPPED and CANCELLED are terminal
@pytest.mark.parametrize('first, second', [
    ('ship', 'ship'),
    ('ship', 'cancel'),
    ('cancel', 'ship'),
    ('cancel', 'cancel'),
])
def test_invalid_transition_changes_nothing(shop, first, second):
    shop.place('O1', 'A', 2, 100)
    getattr(shop, first)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)('O1')
    assert snapshot(shop) == before


# R-O7: unknown order IDs
@pytest.mark.parametrize('action', ['ship', 'cancel'])
def test_unknown_order_raises_key_error(shop, action):
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)('NOPE')
    assert snapshot(shop) == before


# R-O1, R-O6: an ID stays taken after the order reaches a terminal state
@pytest.mark.parametrize('action', ['ship', 'cancel'])
def test_id_cannot_be_reused_after_terminal_state(shop, action):
    shop.place('O1', 'A', 2, 100)
    getattr(shop, action)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, 100)
    assert snapshot(shop) == before
