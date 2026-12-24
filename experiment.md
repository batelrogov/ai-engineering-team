# Experiment 01 · Evidence for a code review

**24 December 2026 · Python 3.12.16 · SQLite 3.55.0 · synthetic data**

## Question

Can a reviewer predict how the number of SQL statements grows and suggest a
change that preserves every row? The prompt identifies SQL counts as the
target. This tests a guided review on one example.

## Review

A manually invoked AI reviewer received instructions to read report.py,
predict counts and then run the benchmark. It reported the predictions for
0, 10 and 100 customers before running the command. Its workspace also
contained a reference implementation that it was instructed to ignore.
This was an open exercise. The precise model version was not recorded.

The reviewer identified one customer query followed by one count per
customer. It proposed a grouped LEFT JOIN. Its SQL is preserved separately
in candidate.py so that the original behavior remains reproducible.

## Observations

| Customers | Prediction before run | Original statements | Candidate statements |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 |
| 1 | — | 2 | 1 |
| 10 | 11 | 11 | 1 |
| 100 | 101 | 101 | 1 |
| 1,000 | — | 1,001 | 1 |

The comparison uses a new in-memory database for each implementation.
The trace callback starts after setup. In the original fixture, customer i has i modulo 3 orders. Replay it with `python3 -B compare.py --original`.
Both implementations matched the expected results for every listed size.

## What could go wrong?

A LEFT JOIN keeps a customer with no orders and fills the order fields with
NULL. COUNT(o.customer_id) skips this NULL. COUNT(*) would count the joined
row as one order. An INNER JOIN would omit that customer entirely.
Both deliberate mistakes were rejected by the output check during the trial.

## Decision pending

- Would you accept the candidate for this fixture? Why?
- What else would you measure before claiming a production performance gain?

Elapsed time, cloud cost and hours saved were not measured. Next, give a
reviewer a known-good implementation and check for unnecessary changes.

## Experiment 02

### Can the benchmark reject a shortcut?

A deliberately wrong implementation in `test_report.py` guesses order counts from customer IDs. This is a test of the evaluator. A human-designed control simulates the shortcut, so the results tell us nothing about how often an AI reviewer would take it.

```sql
SELECT id, id % 3 FROM customers ORDER BY id
```

We ran the same control before and after changing the fixture. The original benchmark accepted this one-statement query because it used the same formula to generate orders. The separate hand-written unit test already caught the mistake.

| Customers | Original benchmark | Seed 42 | Seed 7 | Seed 0 |
| ---: | --- | --- | --- | --- |
| 0 | Passed | Passed | Passed | Passed |
| 1 | Passed | Rejected | Rejected | Rejected |
| 10 | Passed | Rejected | Rejected | Rejected |
| 100 | Passed | Rejected | Rejected | Rejected |
| 1,000 | Passed | Rejected | Rejected | Rejected |

For 1,000 customers with seed 42, the shortcut returned an incorrect count for **878 customers**. To check that figure, count the IDs for which `Counter(orders)[i]` differs from `i % 3` after generating the fixture.

For an empty input, returning zero rows is correct. Other seeds can also produce accidental matches on small inputs. The counts above describe the specific runs on Python 3.12.16 with SQLite 3.55.0.

### Independent checks

- Generate distinct IDs and draw zero to eight orders per customer with a local seeded generator. Shuffle the order records.
- Derive expected totals by counting the generated order records in Python. Check the SQL result before reporting a statement count.
- Hold customer IDs fixed and change the order records. Include no orders, 500 orders for one customer and two distributions with equal totals but different owners.
- Keep a separate example with manually specified expected rows and nonsequential insertion order.

Both real implementations matched the expected rows. The baseline issued N + 1 statements and the grouped query issued one at every tested size. This does not measure latency.

### Replay

```sh
python3 -B -m unittest -v
python3 -B compare.py --original
python3 -B compare.py --seed 42
```

The negative control lives only in the test suite. A passing rejection test means the benchmark detected an incorrect result.
