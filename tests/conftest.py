import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """A fresh store for every test, so no state is shared between tests."""
    return Bookstore({'A': 5, 'B': 3})
