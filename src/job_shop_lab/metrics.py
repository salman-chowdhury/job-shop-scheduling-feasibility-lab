"""Schedule metric calculations."""

from __future__ import annotations

from job_shop_lab.models import Scenario, ScheduledOperation, ScheduleMetrics


def calculate_metrics(
    scenario: Scenario,
    operations: list[ScheduledOperation],
) -> ScheduleMetrics:
    """Calculate completion, tardiness and utilisation metrics."""
    completion_times = {
        job.id: max(operation.end for operation in operations if operation.job_id == job.id)
        for job in scenario.jobs
    }
    makespan = max(operation.end for operation in operations)
    total_flow_time = sum(
        completion_times[job.id] - job.release_time for job in scenario.jobs
    )
    tardiness_by_job = {
        job.id: max(0, completion_times[job.id] - job.due_time) for job in scenario.jobs
    }
    total_tardiness = sum(tardiness_by_job.values())
    on_time_rate = sum(value == 0 for value in tardiness_by_job.values()) / len(scenario.jobs)

    machine_busy_time = {
        machine: sum(
            operation.duration for operation in operations if operation.machine_id == machine
        )
        for machine in scenario.machines
    }
    machine_utilisation = {
        machine: busy_time / makespan for machine, busy_time in machine_busy_time.items()
    }
    average_utilisation = sum(machine_utilisation.values()) / len(machine_utilisation)

    return ScheduleMetrics(
        makespan=makespan,
        total_flow_time=total_flow_time,
        total_tardiness=total_tardiness,
        on_time_rate=on_time_rate,
        average_machine_utilisation=average_utilisation,
        machine_utilisation=machine_utilisation,
        job_completion_times=completion_times,
    )

