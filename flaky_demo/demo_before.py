"""INTENTIONALLY FLAKY: both tests share one module-level store."""
from bookstore.orders import Bookstore

SHOP = Bookstore({'A': 5})


def test_place_order():
    SHOP.place('O1', 'A', 2, 100)
    assert SHOP.stock['A'] == 3


def test_initial_stock():
    assert SHOP.stock['A'] == 5
