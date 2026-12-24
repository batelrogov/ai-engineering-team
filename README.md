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
| [REVIEWER.md](REVIEWER.md) | Pair a role with a task for a manual review. |
| [Performance reviewer](agents/performance-reviewer/instructions.md) | Define the review process, read-only limits and human handoff. |
| [Customer report task](tasks/review-customer-report.md) | Specify the source, metric, input sizes, allowed command and required behavior. |
| [report.py](report.py) | Produce the original report of order counts by customer. |
| [benchmark.py](benchmark.py) | Generate synthetic data, count SQL statements after setup and verify every returned row. |
| [candidate.py](candidate.py) | Keep the proposed query separate so the original stays available for comparison. |
| [compare.py](compare.py) | Run both versions on equivalent data at five sizes. |
| [test_report.py](test_report.py) | Check output order, customers with zero orders and the candidate's one-statement budget. |
| [experiment.md](experiment.md) | Record the predictions, measurements, limitations and open decision. |

## Experiments

### 01 · Can a correct report hide a scaling problem?

The report must include every customer in ID order, even customers who never placed an order.

**Try the review first.** Read [report.py](report.py) and predict how many SQL statements it issues for 100 customers.

To try the guided review with a fresh coding assistant, prepare a temporary folder with only the five inputs below. Run these commands from the repository root in a POSIX shell.

```sh
workdir=$(mktemp -d) || exit 1
mkdir -p "$workdir/agents/performance-reviewer" "$workdir/tasks"
cp REVIEWER.md report.py benchmark.py "$workdir/"
cp agents/performance-reviewer/instructions.md "$workdir/agents/performance-reviewer/"
cp tasks/review-customer-report.md "$workdir/tasks/"
echo "$workdir"
```

Open the printed folder in a new session and ask the assistant to follow `REVIEWER.md`. Record its predictions before the benchmark runs. This exercise uses trusted code. Selecting files limits the supplied context but does not enforce access controls.

**Reproduce the measurements.** Use Python 3.10+ and its standard library from the repository root. These commands run locally without a model, cloud account or API key. The default seed is 42. Use `--original` to replay the first experiment's data.

```sh
python3 -B benchmark.py
python3 -B compare.py
python3 -B compare.py --original
python3 -B compare.py --seed 7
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

### 02 · Can a wrong implementation pass the benchmark?

The [negative control](test_report.py) guesses each customer's order count from the ID. It never reads the orders table. The original benchmark accepted it at all five sizes. The seeded benchmark rejected it in all four nonempty cases with seed 42. With zero customers even the wrong implementation returns the correct empty list.

The [experiment log](experiment.md#experiment-02) explains how to replay the check and why a separate test with hand-written expected rows still matters.

## Target architecture

The planned workflow separates identifying a problem, implementing a change and approving it. Experiment 01 currently covers the manual review and local measurement steps.

```mermaid
flowchart TD
    task["Review task"] --> reviewer["Read-only reviewer"]
    reviewer --> finding{"Actionable finding?"}
    finding -->|No| report["Report observations"]
    finding -->|Yes| developer["Developer agent on a feature branch"]
    developer --> runner["Run tests and benchmark"]
    runner -->|Failed or incomplete| stop["Report blockers"]
    runner -->|Passed| pr["Open or update a draft PR with evidence"]
    pr --> human{"Human review"}
    human -->|Request changes| developer
    human -->|Approve| merge["Human merges"]
```

## Architecture decisions

### ADR 001 · Separate review from measurement

**Decision.** The reviewer predicts an outcome and explains why. A Python tool measures it and verifies the returned data. A person decides whether the evidence is sufficient.

**Trade-off.** Asking a second model for agreement would be easy, but it would leave the SQL claim untested. A benchmark takes work to maintain and only checks the cases it covers. Its advantage is that anyone can rerun it.

**Boundary.** The read-only instructions describe expected behavior. Enforcing that boundary requires permissions and isolation in the execution environment.

### ADR 002 · Separate the reviewer role from the task

**Decision.** Keep the review procedure and read-only limits in the [role](agents/performance-reviewer/instructions.md). Put the input, permitted benchmark and success criteria in the [task](tasks/review-customer-report.md). [REVIEWER.md](REVIEWER.md) selects the pair for a manual run.

**Why.** To review a file parser, the same reviewer could measure memory use as file size grows. Only the task and its benchmark would need to change.

**Trade-off.** A run now depends on two definitions. Record the commit used for both files so another reviewer can reconstruct the instructions. The original [experiment record](experiment.md) predates this split.

### ADR 003 · Assisted development with human approval

**Decision.** The team may prepare a change through a draft pull request. A human retains approval and merge authority.

| Role | Responsibility |
| --- | --- |
| Reviewer | Inspect the assigned code and report the finding, supporting measurements and a proposed fix. Keep the repository read-only. |
| Developer | Create a feature branch, implement the fix there, run checks and attach the diff, test results and before/after measurements to the draft PR. Re-run checks after revisions. |
| Human maintainer | Check the assumptions, request revisions or approve and merge the reviewed commit. |

**Why.** A developer can save time preparing a reproducible patch. Passing a benchmark still leaves a judgment call about whether its inputs represent real usage. For example, the customer report needs a test with order counts that do not follow the benchmark's repeating pattern.

**Boundary.** This is a design decision. Before enabling automated writes, restrict the developer to its working branch and enforce human review on the target branch. Neither agent may approve its own work, merge, enable auto-merge or push to `main`.

### ADR 004 · Evaluate correctness independently of the proposed query

**Decision.** Generate one set of customer and order records per size. Run each implementation against its own fresh copy. Count the input orders in Python with `Counter` and check all returned rows before accepting the SQL statement count. Keep a separate hand-written example and an intentionally wrong implementation as controls.

**Trade-off.** A published seed makes a failure easy to reproduce. Anyone who reads the fixture can also predict its data. These are public regression tests. A later evaluation of agent performance should reserve unseen cases outside the development workspace.

## Roadmap

- [x] Record a guided review and publish a reproducible comparison.
- [ ] Add a known-good case and check whether the reviewer recommends unnecessary changes.
- [ ] Record the model version, prompt revision and tool results for each run.
- [ ] Build a single-agent runner with restricted tools and human approval.
- [ ] Trigger an isolated review from a pull request and report findings.
- [ ] Let a developer agent prepare a tested draft PR under the limits in ADR 003.
- [ ] Compare one reviewer with a reviewer and a test agent on the same cases. Track correctness, false positives, runtime and cost before adding more roles.
