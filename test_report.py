import sqlite3
import unittest
from contextlib import closing

from benchmark import measure
from candidate import grouped
from report import summary


class ReportTest(unittest.TestCase):
    def test_output_and_query_count(self):
        for size in (0, 1, 2, 3, 10, 100, 1000):
            with self.subTest(size=size):
                # measure validates every row against the fixture's expected counts.
                self.assertEqual(measure(size, grouped), 1)
                self.assertGreaterEqual(measure(size, summary), 1)

    def test_out_of_order_ids_and_a_customer_without_orders(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE customers(id INTEGER UNIQUE);
                CREATE TABLE orders(customer_id INTEGER);
                INSERT INTO customers VALUES (3), (1), (2);
                INSERT INTO orders VALUES (1), (3), (1);
            """)
            expected = [(1, 2), (2, 0), (3, 1)]
            self.assertEqual(summary(db), expected)
            statements = []
            db.set_trace_callback(statements.append)
            self.assertEqual(grouped(db), expected)
            self.assertEqual(len(statements), 1)


if __name__ == "__main__":
    unittest.main()
