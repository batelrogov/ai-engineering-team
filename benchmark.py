"""Count SQL statements only after creating a reproducible SQLite fixture."""

import argparse
import sqlite3
from collections import Counter
from contextlib import closing
from random import Random

from report import summary

DEFAULT_SEED = 42
SIZES = (0, 1, 10, 100, 1000)


def build_fixture(n, seed=DEFAULT_SEED):
    """Return customer IDs and one customer ID per order. None replays Experiment 01."""
    if n < 0:
        raise ValueError("Customer count cannot be negative")
    if seed is None:
        customers = list(range(n))
        orders = [i for i in customers for _ in range(i % 3)]
    else:
        rng = Random(seed)
        customers = rng.sample(range(1, 10 * n + 1), n)
        orders = [i for i in customers for _ in range(rng.randrange(9))]
        rng.shuffle(orders)
    return customers, orders


def measure_fixture(customers, orders, implementation):
    """Check the output against the input rows before reporting statement count."""
    counts = Counter(orders)
    expected = [(i, counts[i]) for i in sorted(customers)]
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE customers(id INTEGER PRIMARY KEY);
            CREATE TABLE orders(customer_id INTEGER);
            CREATE INDEX by_customer ON orders(customer_id);
        """)
        db.executemany("INSERT INTO customers VALUES (?)", ((i,) for i in customers))
        db.executemany("INSERT INTO orders VALUES (?)", ((i,) for i in orders))

        queries = []
        db.set_trace_callback(queries.append)
        try:
            result = implementation(db)
        finally:
            db.set_trace_callback(None)
        if result != expected:
            raise AssertionError("Missing, unordered or incorrect customer counts")
        return len(queries)


def measure(n, implementation=summary, *, seed=DEFAULT_SEED):
    customers, orders = build_fixture(n, seed)
    return measure_fixture(customers, orders, implementation)


def seed_from_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Fixture seed (default 42)")
    options.add_argument("--original", action="store_true", help="Replay the original ID pattern")
    args = parser.parse_args()
    return None if args.original else args.seed


if __name__ == "__main__":
    seed = seed_from_cli()
    print("Original fixture" if seed is None else f"Fixture seed = {seed}")
    for size in SIZES:
        print(f"{size:4} customers | {measure(size, seed=seed):4} SQL statements | output correct")
