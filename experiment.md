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
The trace callback starts after setup. Customer i has i modulo 3 orders.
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
