"""Isolated reviewer proposal for comparison with the original report."""


def grouped(db):
    """Return every customer ID and order count, ordered by ID."""
    return list(db.execute("""
        SELECT c.id, COUNT(o.customer_id)
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.id
        GROUP BY c.id
        ORDER BY c.id
    """))
