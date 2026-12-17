# Job-Shop Scheduling Feasibility Lab

**A printer is down. Which pickups are at risk?** Change the delay, compare job order and download two plans. This fictional example runs on your phone without credentials.

[**Try the workshop planner →**](https://salman-chowdhury.github.io/portfolio/workshop/) · [Code and sample output](showcase/) · [Python vs JavaScript checks](tests/test_browser_parity.py)

![The fictional shop with a 60-minute printer delay. Two of five jobs meet pickup in booking order and five meet it in earliest-pickup order.](docs/workshop.jpg)

The underlying Python project models fixed-machine scheduling, downtime and duration risk. The browser version covers a smaller print-shop scenario. Independent checks compare 364 schedules against the Python reference. See [assumptions, reproduction and limits](showcase/README.md).

> **Independent prototype**
>
> This repository was created as a personal feasibility study before project
> selection. It is not an official DECO7381 team submission and does not claim
> endorsement by The University of Queensland, the course or an industry partner.

## Reviewer walkthrough

[Constraint tests](tests/test_scheduler.py) · [Architecture](docs/ARCHITECTURE.md) · [Measured comparison](docs/reviewer-guide.md)

A compact example of Python domain modelling, input validation, testable scheduling rules and communicating operational trade-offs. This is fixed-machine job-shop scheduling; it does not implement the alternative-machine choices of the separate FloorSync flexible job-shop team project.

## What it demonstrates

The prototype turns a validated workshop scenario into a feasible, non-preemptive
schedule while respecting:

- job release times;
- operation precedence;
- one operation per machine at a time; and
- known machine downtime.

It compares four transparent dispatching policies:

| Rule | Decision logic |
|---|---|
| FCFS | Earliest-released job first |
| SPT | Shortest ready operation first |
| EDD | Earliest job due date first |
| Priority | Highest business priority, then due date |

The dashboard adds a Gantt view, current-time operation states, rule comparison,
machine utilisation, disruption impact and Monte Carlo processing-time variability.

These rules produce feasible schedules; they do **not** guarantee a global optimum.

## Architecture

```text
Validated scenario JSON
        → dispatch-rule scheduler
        → feasible machine timelines
        → delivery/utilisation metrics
        → downtime replanning + Monte Carlo simulation
        → CLI / Streamlit dashboard
```

See [Architecture](docs/ARCHITECTURE.md) and
[Feasibility findings](docs/FEASIBILITY_FINDINGS.md).

## Installation

Requires Python 3.11 or newer.

```bash
git clone https://github.com/salman-chowdhury/job-shop-scheduling-feasibility-lab.git
cd job-shop-scheduling-feasibility-lab
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Run the prototype

```bash
# Regenerate the deterministic scenario
python -m job_shop_lab.cli generate-demo --output data/demo.json

# Build an SPT schedule and save the result
python -m job_shop_lab.cli schedule \
  --input data/demo.json --rule spt --output results/spt-schedule.json

# Compare FCFS, SPT, EDD and priority
python -m job_shop_lab.cli compare --input data/demo.json

# Run 100 processing-time variability trials
python -m job_shop_lab.cli simulate \
  --input data/demo.json --rule spt --trials 100 --variability 0.15

# Launch the dashboard
streamlit run app.py
```

## Quality checks

```bash
ruff check .
mypy src
pytest
```

GitHub Actions runs these checks on Python 3.11 and 3.12.

## Scenario schema

The JSON input contains:

- `machines`: unique machine identifiers;
- `jobs`: release time, due time, priority and ordered operations;
- each operation's machine, duration and route sequence; and
- optional machine downtime intervals.

All references and route sequences are validated before scheduling.

## Metrics

- makespan;
- total job flow time;
- total tardiness;
- on-time completion rate; and
- per-machine and average utilisation.

## Current limitations

- Synthetic scenario only.
- Deterministic, non-preemptive operations.
- No labour, tooling, material or setup-time constraints.
- Downtime is known before replanning; no streaming event source.
- Monte Carlo trials reschedule under sampled durations, so they measure policy
  behaviour rather than robustness of one frozen production plan.
- Dispatching rules are heuristics, not an optimisation proof.

## Safety and decision-use note

This is an exploratory software prototype. Its results should not be used for
production, staffing, contractual delivery promises or financial decisions until
validated against real operational data and agreed business constraints.

## Licence

MIT — see [LICENSE](LICENSE).
