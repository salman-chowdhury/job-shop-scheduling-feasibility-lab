# Architecture

## Pipeline

```text
Scenario JSON
    │
    ▼
Pydantic validation
    │
    ▼
Dispatch-rule scheduler ────── machine downtime
    │
    ├── feasible operation timeline
    ├── delivery and utilisation metrics
    └── repeated duration-risk trials
             │
             ▼
       CLI / Streamlit UI
```

## Modules

| Module | Responsibility |
|---|---|
| `models.py` | Scenario, job, operation, downtime, schedule and metric models |
| `scheduler.py` | Feasible serial schedule generation and rule comparison |
| `metrics.py` | Makespan, flow time, tardiness, on-time rate and utilisation |
| `simulation.py` | Seeded Monte Carlo duration perturbation and policy summaries |
| `data_io.py` | Validated JSON load/save and demo recovery |
| `demo.py` | Deterministic four-machine, six-job example |
| `cli.py` | Reproducible command-line workflows |
| `app.py` | Gantt dashboard, live operation states, disruption controls and comparisons |

## Scheduling method

Only the next precedence-feasible operation from each job is considered. For each
candidate, the scheduler calculates the earliest start from the job-ready time,
machine-ready time and downtime calendar. It advances to the earliest decision time
and applies FCFS, SPT, EDD or priority as a transparent tie-breaking policy.

Every committed operation updates both its job and machine availability. This
guarantees route precedence and prevents machine overlap for the constraints
represented by the model.

## Replanning

Machine downtime is represented as an unavailable interval. When an operation
would overlap that interval, its start is moved to the end of the outage. The
schedule is then rebuilt, allowing the dashboard to compare baseline and disrupted
makespan.

This is full deterministic replanning, not incremental optimisation of an already
partially executed shop floor.

## Deliberate exclusions

The MVP contains no database, authentication, message broker, cloud dependency or
external scheduling service. Those are deployment concerns and do not help answer
the initial feasibility question.
