"""Deterministic dispatch-rule job-shop scheduler."""

from __future__ import annotations

from enum import StrEnum

from job_shop_lab.metrics import calculate_metrics
from job_shop_lab.models import (
    JobSpec,
    MachineDowntime,
    OperationSpec,
    Scenario,
    ScheduledOperation,
    ScheduleResult,
)


class DispatchRule(StrEnum):
    """Transparent baseline priority rules."""

    FCFS = "fcfs"
    SPT = "spt"
    EDD = "edd"
    PRIORITY = "priority"


def _move_past_downtime(
    start: int,
    duration: int,
    downtimes: list[MachineDowntime],
) -> int:
    """Move an operation until it no longer overlaps known downtime."""
    candidate = start
    for downtime in sorted(downtimes, key=lambda item: item.start):
        overlaps = candidate < downtime.end and candidate + duration > downtime.start
        if overlaps:
            candidate = downtime.end
    return candidate


def _priority_key(rule: DispatchRule, job: JobSpec, operation: OperationSpec) -> tuple[object, ...]:
    if rule is DispatchRule.SPT:
        return (operation.duration, job.due_time, job.id)
    if rule is DispatchRule.EDD:
        return (job.due_time, operation.duration, job.id)
    if rule is DispatchRule.PRIORITY:
        return (-job.priority, job.due_time, operation.duration, job.id)
    return (job.release_time, job.id, operation.sequence)


def build_schedule(scenario: Scenario, rule: DispatchRule | str) -> ScheduleResult:
    """Build a feasible non-preemptive schedule using a dispatching rule.

    The algorithm repeatedly considers the next precedence-feasible operation
    from every job, advances to the earliest possible decision time, and uses
    the selected rule to break competition among ready operations.
    """
    selected_rule = DispatchRule(rule)
    next_operation = {job.id: 0 for job in scenario.jobs}
    job_available = {job.id: job.release_time for job in scenario.jobs}
    machine_available = dict.fromkeys(scenario.machines, 0)
    machine_downtimes = {
        machine: [item for item in scenario.downtimes if item.machine_id == machine]
        for machine in scenario.machines
    }
    scheduled: list[ScheduledOperation] = []
    total_operations = sum(len(job.operations) for job in scenario.jobs)

    while len(scheduled) < total_operations:
        candidates: list[tuple[int, JobSpec, OperationSpec]] = []
        for job in scenario.jobs:
            index = next_operation[job.id]
            route = job.ordered_operations
            if index >= len(route):
                continue
            operation = route[index]
            earliest = max(job_available[job.id], machine_available[operation.machine_id])
            earliest = _move_past_downtime(
                earliest,
                operation.duration,
                machine_downtimes[operation.machine_id],
            )
            candidates.append((earliest, job, operation))

        decision_time = min(candidate[0] for candidate in candidates)
        ready = [candidate for candidate in candidates if candidate[0] == decision_time]
        start, job, operation = min(
            ready,
            key=lambda candidate: _priority_key(selected_rule, candidate[1], candidate[2]),
        )
        end = start + operation.duration
        scheduled.append(
            ScheduledOperation(
                operation_id=operation.id,
                job_id=job.id,
                machine_id=operation.machine_id,
                sequence=operation.sequence,
                start=start,
                end=end,
                duration=operation.duration,
            )
        )
        next_operation[job.id] += 1
        job_available[job.id] = end
        machine_available[operation.machine_id] = end

    scheduled.sort(key=lambda operation: (operation.start, operation.machine_id, operation.job_id))
    return ScheduleResult(
        scenario_name=scenario.name,
        rule=selected_rule.value,
        operations=scheduled,
        metrics=calculate_metrics(scenario, scheduled),
    )


def compare_rules(scenario: Scenario) -> list[ScheduleResult]:
    """Evaluate every baseline rule on an identical scenario."""
    return [build_schedule(scenario, rule) for rule in DispatchRule]

