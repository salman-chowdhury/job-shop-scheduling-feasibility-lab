"""Monte Carlo duration-variability simulation for dispatch policies."""

from __future__ import annotations

import numpy as np

from job_shop_lab.models import JobSpec, OperationSpec, Scenario, SimulationSummary
from job_shop_lab.scheduler import DispatchRule, build_schedule


def _perturb_scenario(
    scenario: Scenario,
    rng: np.random.Generator,
    variability: float,
) -> Scenario:
    jobs: list[JobSpec] = []
    for job in scenario.jobs:
        operations: list[OperationSpec] = []
        for operation in job.ordered_operations:
            multiplier = max(0.25, float(rng.normal(1.0, variability)))
            duration = max(1, int(round(operation.duration * multiplier)))
            operations.append(operation.model_copy(update={"duration": duration}))
        jobs.append(job.model_copy(update={"operations": operations}))
    return scenario.model_copy(update={"jobs": jobs})


def simulate_policy(
    scenario: Scenario,
    rule: DispatchRule | str,
    trials: int = 100,
    variability: float = 0.15,
    seed: int = 42,
) -> SimulationSummary:
    """Estimate schedule-policy robustness under uncertain processing times."""
    if trials < 1:
        raise ValueError("trials must be at least one")
    if not 0.0 <= variability <= 1.0:
        raise ValueError("variability must be between zero and one")

    selected_rule = DispatchRule(rule)
    rng = np.random.default_rng(seed)
    makespans: list[int] = []
    tardiness: list[int] = []
    on_time_rates: list[float] = []

    for _ in range(trials):
        perturbed = _perturb_scenario(scenario, rng, variability)
        result = build_schedule(perturbed, selected_rule)
        makespans.append(result.metrics.makespan)
        tardiness.append(result.metrics.total_tardiness)
        on_time_rates.append(result.metrics.on_time_rate)

    return SimulationSummary(
        rule=selected_rule.value,
        trials=trials,
        variability=variability,
        mean_makespan=float(np.mean(makespans)),
        p95_makespan=float(np.percentile(makespans, 95)),
        mean_total_tardiness=float(np.mean(tardiness)),
        p95_total_tardiness=float(np.percentile(tardiness, 95)),
        mean_on_time_rate=float(np.mean(on_time_rates)),
    )

