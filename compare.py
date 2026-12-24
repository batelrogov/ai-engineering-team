from benchmark import measure
from candidate import grouped


if __name__ == "__main__":
    print("Customers | Baseline SQL | Candidate SQL")
    for size in (0, 1, 10, 100, 1000):
        print(f"{size:9} | {measure(size):12} | {measure(size, grouped):13}")
