# Feasibility Findings

**Status:** independent software prototype using synthetic workshop data.

## What the MVP establishes

- A compact typed model can represent machines, jobs, ordered routes, delivery
  targets, priorities and downtime.
- Transparent dispatching rules can produce schedules that respect precedence,
  release times, machine capacity and known outages.
- Alternative policies can be compared using delivery and utilisation metrics.
- A disruption can be injected and the schedule rebuilt without changing the
  underlying data model.
- Seeded duration-variability trials provide an initial view of policy sensitivity.
- The same scheduling functions support automated tests, CLI use and a dashboard.

## What remains unproven

- Which constraints exist in the partner's real workshop.
- Whether duration estimates are reliable or systematically biased.
- The scale at which the heuristic implementation remains sufficiently fast.
- Whether business users prioritise tardiness, throughput, utilisation, stability
  or another objective.
- How a replanner should treat completed and currently running operations.
- Whether machine operators can use and trust the proposed views.

## Data required from a project partner

1. Machine/work-centre identifiers and calendars.
2. Historical work orders and ordered operation routes.
3. Planned versus actual processing and setup times.
4. Release times, due dates, quantities and business priorities.
5. Downtime, maintenance and operator-availability records.
6. Examples of manual overrides and the reasons behind them.

## Suggested evaluation metrics

- makespan and throughput;
- mean and 95th-percentile job lateness;
- weighted tardiness for priority orders;
- on-time completion rate;
- machine utilisation and queue time;
- schedule stability after disruption;
- computation time to produce a revised plan; and
- operator override/acceptance rate in usability trials.

## Conservative next-stage plan

1. Map the partner's terminology and constraints into the scenario schema.
2. Import a small, de-identified historical dataset.
3. Reproduce the partner's current/manual dispatch baseline.
4. Agree on one primary and two guardrail metrics.
5. Compare heuristic rules before adding an exact or metaheuristic optimiser.
6. Add frozen completed work and in-progress operations to replanning.
7. Evaluate explanations and manual override controls with intended users.

## Optimisation path

If the baseline proves useful, a later version could add CP-SAT, mixed-integer
programming or constraint programming. That step should follow real constraint and
objective discovery; otherwise a mathematically sophisticated optimiser may solve
the wrong problem.

## Explicit limitation

Results from the bundled scenario and Monte Carlo runs are software-validation
evidence only. They are not evidence of production benefit or optimality.

