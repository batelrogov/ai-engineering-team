import sqlite3
import unittest
from contextlib import closing

from benchmark import SIZES, build_fixture, measure, measure_fixture
from candidate import grouped
from report import summary


def pattern_only(db):
    """Deliberately wrong control. It guesses the total without reading orders."""
    return list(db.execute("SELECT id, id % 3 FROM customers ORDER BY id"))


class ReportTest(unittest.TestCase):
    def test_output_and_query_count(self):
        for seed in (None, 0, 7, 42):
            for size in (0, 1, 2, 3, 10, 100, 1000):
                with self.subTest(size=size, seed=seed):
                    self.assertEqual(measure(size, grouped, seed=seed), 1)
                    self.assertEqual(measure(size, summary, seed=seed), size + 1)

    def test_reproducible_fixture(self):
        first = build_fixture(100, seed=42)
        self.assertEqual(first, build_fixture(100))
        self.assertNotEqual(first, build_fixture(100, seed=7))

    def test_original_pattern_passes_the_wrong_report(self):
        # Preserve the evidence for the blind spot in the original benchmark.
        for size in SIZES:
            with self.subTest(size=size):
                self.assertEqual(measure(size, pattern_only, seed=None), 1)

    def test_seeded_fixture_exposes_the_wrong_report(self):
        # An empty result cannot distinguish the two approaches.
        for seed in (0, 7, 42):
            self.assertEqual(measure(0, pattern_only, seed=seed), 1)
            for size in (1, 10, 100, 1000):
                with self.subTest(size=size, seed=seed):
                    with self.assertRaisesRegex(AssertionError, "incorrect customer counts"):
                        measure(size, pattern_only, seed=seed)

    def test_fixed_customers_with_changing_orders(self):
        customers = [42, 7, 91]
        for orders in ([], [42] * 500, [42, 42, 42, 91], [7, 7, 7, 91]):
            with self.subTest(order_count=len(orders), first=orders[:1]):
                self.assertEqual(measure_fixture(customers, orders, summary), 4)
                self.assertEqual(measure_fixture(customers, orders, grouped), 1)

    def test_out_of_order_ids_and_a_customer_without_orders(self):
        # A hand-written example also checks correctness independently of the generator.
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
