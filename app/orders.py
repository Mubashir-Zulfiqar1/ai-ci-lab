def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types).
    Optimised: int/float and list.append are bound to locals so the
    loop avoids repeated global lookups."""
    _int = int
    _float = float
    orders = []
    append = orders.append
    for line in lines:
        parts = line.split(",")
        if len(parts) < 4:
            raise ValueError("bad order line: %r" % line)
        append({
            "id": _int(parts[0]),
            "item": parts[1],
            "qty": _int(parts[2]),
            "price": _float(parts[3]),
        })
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
