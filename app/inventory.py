def add_stock(stock, item, qty):
    """Add qty of item to the stock dict and return it."""
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty of item from the stock dict and return it.

    Raises ValueError if the requested quantity is more than
    the stock held (or the item is not in stock).
    """
    if qty > stock.get(item, 0):
        raise ValueError("not enough stock of %r" % item)
    stock[item] = stock[item] - qty
    return stock


def low_stock(stock, threshold):
    """Return the items whose quantity is below threshold."""
    return [item for item, qty in stock.items() if qty < threshold]
