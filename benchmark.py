import sqlite3
from contextlib import closing
from report import summary

def measure(n, implementation=summary):
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
        CREATE TABLE customers(id INTEGER PRIMARY KEY);
        CREATE TABLE orders(customer_id INTEGER);
        CREATE INDEX by_customer ON orders(customer_id);
        """)
        db.executemany("INSERT INTO customers VALUES (?)", ((i,) for i in range(n)))
        db.executemany("INSERT INTO orders VALUES (?)",
                       ((i,) for i in range(n) for _ in range(i % 3)))
        queries = []
        db.set_trace_callback(queries.append)
        result = implementation(db)
        db.set_trace_callback(None)
        if result != [(i, i % 3) for i in range(n)]:
            raise AssertionError("Missing, unordered or incorrect customer counts")
        return len(queries)

if __name__ == "__main__":
    for size in (0, 1, 10, 100, 1000):
        print(f"{size:4} customers | {measure(size):4} SQL statements | output correct")
