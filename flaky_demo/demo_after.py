"""Repaired: every test receives its own store from a fixture."""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 5})


def test_place_order(shop):
    shop.place('O1', 'A', 2, 100)
    assert shop.stock['A'] == 3


def test_initial_stock(shop):
    assert shop.stock['A'] == 5
