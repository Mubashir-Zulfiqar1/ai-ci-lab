import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_new_item():
    stock = {}
    add_stock(stock, "pen", 10)
    assert stock == {"pen": 10}


@pytest.mark.core
def test_add_stock_existing_item():
    stock = {"pen": 10}
    add_stock(stock, "pen", 5)
    assert stock["pen"] == 15


@pytest.mark.core
def test_remove_stock():
    stock = {"pen": 10}
    remove_stock(stock, "pen", 4)
    assert stock["pen"] == 6


def test_remove_stock_too_much_raises():
    stock = {"pen": 3}
    with pytest.raises(ValueError):
        remove_stock(stock, "pen", 5)


def test_remove_stock_missing_item_raises():
    stock = {}
    with pytest.raises(ValueError):
        remove_stock(stock, "book", 1)


def test_low_stock():
    stock = {"pen": 10, "book": 2, "eraser": 0}
    assert low_stock(stock, 5) == ["book", "eraser"]


def test_low_stock_none():
    stock = {"pen": 10, "book": 8}
    assert low_stock(stock, 5) == []
