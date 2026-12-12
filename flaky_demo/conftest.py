import os
import random


def pytest_collection_modifyitems(items):
    """Shuffle test order reproducibly when ORDER_SEED is set."""
    seed = os.environ.get('ORDER_SEED')
    if seed is not None:
        random.Random(int(seed)).shuffle(items)
