# Scheduling evidence and trade-offs

This independent personal feasibility prototype predates selection of the separate FloorSync team project. It is not the team's deliverable or a claim of sole authorship of FloorSync.

## Run and inspect

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m ruff check .
python -m mypy src
python -m job_shop_lab.cli compare --input data/demo.json
```

On 5 September 2026, **21 tests**, Ruff and mypy passed locally. The fixture contains 6 jobs, 4 machines and 21 operations.

| Policy | Makespan | Total tardiness | On-time fraction |
| --- | ---: | ---: | ---: |
| FCFS | 38 | 16 | 0.5000 |
| SPT | 41 | 20 | 0.6667 |
| EDD | 38 | 13 | 0.5000 |
| Priority | 38 | 13 | 0.5000 |

Times are synthetic model units. These are one-fixture results, not a general ranking. SPT completes a larger fraction of jobs on time here but has a worse makespan and total tardiness. Choosing an objective changes what “better” means.

## Code tour

- `src/job_shop_lab/models.py`: input contracts and validation.
- `src/job_shop_lab/scheduler.py`: dispatching and feasible machine timelines.
- `src/job_shop_lab/metrics.py`: delivery and utilisation measures.
- `src/job_shop_lab/simulation.py`: repeatable duration variability experiments.
- `tests/test_scheduler.py`: precedence, machine non-overlap, downtime, deterministic behaviour, invalid input and CLI checks.

The model has a fixed machine per operation; it does not claim flexible machine assignment, globally optimal schedules, energy optimisation, safety-critical certification or real factory validation.
