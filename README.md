# AI Engineering Team

An independent reference implementation. The first experiment uses one manually
invoked AI reviewer and a local SQLite benchmark. No API keys, cloud services,
or external packages are needed to reproduce the measurements.

## Experiment 01 · Can a correct report hide a scaling problem?

A report must return every customer in ID order, including customers who have
never placed an order. Both implementations return the expected rows. How many
SQL statements does each issue for 100 customers?

1. Read the eight lines in [report.py](report.py). Make a prediction.
2. Run the commands below with Python 3.10+ from the repository root.
3. Inspect [the candidate](candidate.py). Why does it count a column from
   the orders table? Try replacing that count with COUNT(*) and rerun the tests.
4. Read the [experiment record](experiment.md) and decide whether to accept the change.

```sh
python3 -B benchmark.py
python3 -B compare.py
python3 -B -m unittest -v
```

## ADR 001 · Separate review from measurement

A reviewer can suggest an improvement and still get the result wrong.
The reviewer makes a prediction, a local tool measures SQL statements and
checks the returned rows, and a person decides whether to apply the change.
A second model agreeing with the first would leave the data untested.

| Responsibility | Implementation |
| --- | --- |
| Define the read-only task | [REVIEWER.md](REVIEWER.md) |
| Count statements after setup and check every row | [benchmark.py](benchmark.py) |
| Compare both implementations on the same fixture design | [compare.py](compare.py) |
| Check missing orders, ordering and the candidate's statement budget | [test_report.py](test_report.py) |

To repeat the review itself, give a fresh coding assistant a temporary folder
containing only REVIEWER.md, report.py and benchmark.py. Ask it to follow
REVIEWER.md and record the prediction before executing the benchmark.
Use a trusted fixture. A prompt alone cannot enforce read-only permissions.

The agent runtime and GitHub integration are future work. This repository
contains the instructions, code and evidence for the first exercise.
