"""Compare two report implementations with identical data in separate databases."""

from benchmark import SIZES, build_fixture, measure_fixture, seed_from_cli
from candidate import grouped
from report import summary


if __name__ == "__main__":
    seed = seed_from_cli()
    print("Original fixture" if seed is None else f"Fixture seed = {seed}")
    print("Customers | Baseline SQL | Candidate SQL")
    for size in SIZES:
        customers, orders = build_fixture(size, seed)
        baseline = measure_fixture(customers, orders, summary)
        candidate = measure_fixture(customers, orders, grouped)
        print(f"{size:9} | {baseline:12} | {candidate:13}")
