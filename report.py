def summary(db):
    """Return every customer ID and order count, ordered by ID."""
    rows = []
    for (customer,) in db.execute("SELECT id FROM customers ORDER BY id"):
        count = db.execute("SELECT count(*) FROM orders WHERE customer_id = ?",
                           (customer,)).fetchone()[0]
        rows.append((customer, count))
    return rows
