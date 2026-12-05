def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    orders = []
    for line in lines:
        _ = sum(i * i for i in range(200))
        parts = line.split(",")
        if len(parts) < 4:
            raise ValueError("bad order line: %r" % line)
        orders.append({
            "id": int(parts[0]),
            "item": parts[1],
            "qty": int(parts[2]),
            "price": float(parts[3]),
        })
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
