# Experiment 01 · Customer order report

Review `summary(db)` in `report.py`. The report must return each customer ID exactly once, in ascending order, with the correct order count. Include customers with zero orders.

- **Metric** — Count SQL statements executed during the call to `summary`. Exclude database setup.
- **Prediction** — Give counts for 0, 10 and 100 customers before you run the benchmark.
- **Permitted command** — Run only `python3 -B benchmark.py` from the project root. This trusted fixture uses an in-memory SQLite database.
- **Deliverable** — Answer in Hebrew. Include all observed sizes and mark any sizes without a prior prediction. Include a regression case for a customer with zero orders.
