# AI Engineering Team

An independent reference implementation for building a personal team of AI engineering agents. The first experiment asks **how a reviewer can prove that a proposed change preserves the result while issuing fewer SQL statements**.

## Vision

Give a developer a small team that can review a change, propose a patch and test it. Each recommendation should include evidence the developer can reproduce before deciding whether to merge.

## Problem statement

A coding assistant can suggest a faster query. Functional tests can confirm that a report returns the right rows. Neither tells us how many queries the report actually issued. An engineering team needs a repeatable way to check both the claim and the behavior users depend on.

## Current implementation

One manually invoked AI reviewer, one local SQLite benchmark and a human decision. The repository contains the review instructions, two Python implementations and the tests. Automated model calls, GitHub triggers and agent coordination are planned.

| File | Responsibility |
| --- | --- |
| [REVIEWER.md](REVIEWER.md) | Give the reviewer a narrow task, an allowed command and a stopping point. |
| [report.py](report.py) | Produce the original report of order counts by customer. |
| [benchmark.py](benchmark.py) | Generate synthetic data, count SQL statements after setup and verify every returned row. |
| [candidate.py](candidate.py) | Keep the proposed query separate so the original stays available for comparison. |
| [compare.py](compare.py) | Run both versions on equivalent data at five sizes. |
| [test_report.py](test_report.py) | Check output order, customers with zero orders and the candidate's one-statement budget. |
| [experiment.md](experiment.md) | Record the predictions, measurements, limitations and open decision. |

## Experiments

### 01 · Can a correct report hide a scaling problem?

The report must include every customer in ID order, even customers who never placed an order.

**Try the review first.** Read [report.py](report.py) and predict how many SQL statements it issues for 100 customers. To repeat the AI exercise, start a fresh coding assistant in a temporary folder containing only `REVIEWER.md`, `report.py` and `benchmark.py`. Ask it to follow the instructions and record its prediction before running the benchmark. Use only trusted code for this local exercise.

**Reproduce the measurements.** From the repository root, run these commands with Python 3.10+ and its standard library. They run locally without a model, cloud account or API key.

```sh
python3 -B benchmark.py
python3 -B compare.py
python3 -B -m unittest -v
```

| Customers | Original SQL statements | Proposed SQL statements |
| ---: | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 2 | 1 |
| 10 | 11 | 1 |
| 100 | 101 | 1 |
| 1,000 | 1,001 | 1 |

Both versions returned the expected rows at all five sizes. This measures statement count only. Latency, cloud cost and engineering time remain unmeasured.

**Try breaking the fix.** In a local copy of `candidate.py`, replace `COUNT(o.customer_id)` with `COUNT(*)` and rerun the tests. Which customer gets the wrong total even though the query count stays at one? Restore the original expression after the exercise.

The [experiment record](experiment.md) describes the original guided run, including what the reviewer could access. One example cannot establish general review accuracy.

## Target architecture

The proposed workflow gives each role a limited scope. A coordinator would select the roles needed for a change, collect their findings and pass proposed patches to an isolated runner. A human would review the evidence before any merge.

```mermaid
flowchart TD
    input["Developer task or pull request"] --> coordinator["Coordinator"]
    coordinator --> review["Review agent"]
    coordinator --> qa["Test agent"]
    review --> patch["Proposed patch"]
    patch --> runner["Isolated test runner"]
    qa --> runner
    runner --> evidence["Results and measurements"]
    review --> evidence
    evidence --> decision{"Human review"}
    decision -->|Revise| coordinator
    decision -->|Accept| ready["Ready for merge"]
```

## Architecture decisions

### ADR 001 · Separate review from measurement

**Decision.** The reviewer predicts an outcome and explains why. A Python tool measures it and verifies the returned data. A person decides whether the evidence is sufficient.

**Trade-off.** Asking a second model for agreement would be easy, but it would leave the SQL claim untested. A benchmark takes work to maintain and only checks the cases it covers. Its advantage is that anyone can rerun it.

**Boundary.** The read-only instructions describe expected behavior. Enforcing that boundary requires permissions and isolation in the execution environment.

## Roadmap

- [x] Record a guided review and publish a reproducible comparison.
- [ ] Add a known-good case and check whether the reviewer recommends unnecessary changes.
- [ ] Record the model version, prompt revision and tool results for each run.
- [ ] Build a single-agent runner with restricted tools and human approval.
- [ ] Trigger an isolated review from a pull request and report findings.
- [ ] Compare one reviewer with a reviewer and a test agent on the same cases. Track correctness, false positives, runtime and cost before adding more roles.
