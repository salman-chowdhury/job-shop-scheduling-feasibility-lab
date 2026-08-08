"""Validated domain models for scheduling, simulation and replanning."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class OperationSpec(BaseModel):
    """One ordered operation in a job route."""

    id: str = Field(min_length=1)
    machine_id: str = Field(min_length=1)
    duration: int = Field(gt=0, description="Planned processing time in abstract time units")
    sequence: int = Field(ge=0)


class JobSpec(BaseModel):
    """A job with an ordered machine route and delivery target."""

    id: str = Field(min_length=1)
    release_time: int = Field(default=0, ge=0)
    due_time: int = Field(gt=0)
    priority: int = Field(default=1, ge=1, le=5)
    operations: list[OperationSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_operations(self) -> JobSpec:
        operation_ids = [operation.id for operation in self.operations]
        sequences = [operation.sequence for operation in self.operations]
        if len(operation_ids) != len(set(operation_ids)):
            raise ValueError(f"Job {self.id} contains duplicate operation IDs")
        if len(sequences) != len(set(sequences)):
            raise ValueError(f"Job {self.id} contains duplicate operation sequence numbers")
        if sorted(sequences) != list(range(len(sequences))):
            raise ValueError(f"Job {self.id} operation sequences must be contiguous from zero")
        return self

    @property
    def ordered_operations(self) -> list[OperationSpec]:
        return sorted(self.operations, key=lambda operation: operation.sequence)


class MachineDowntime(BaseModel):
    """A known period during which a machine cannot process work."""

    machine_id: str = Field(min_length=1)
    start: int = Field(ge=0)
    duration: int = Field(gt=0)
    reason: str = "Unplanned outage"

    @property
    def end(self) -> int:
        return self.start + self.duration


class Scenario(BaseModel):
    """Complete scheduling input."""

    name: str = Field(min_length=1)
    machines: list[str] = Field(min_length=1)
    jobs: list[JobSpec] = Field(min_length=1)
    downtimes: list[MachineDowntime] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_references(self) -> Scenario:
        if len(self.machines) != len(set(self.machines)):
            raise ValueError("Machine IDs must be unique")
        job_ids = [job.id for job in self.jobs]
        if len(job_ids) != len(set(job_ids)):
            raise ValueError("Job IDs must be unique")
        known_machines = set(self.machines)
        referenced = {
            operation.machine_id for job in self.jobs for operation in job.operations
        }
        referenced.update(downtime.machine_id for downtime in self.downtimes)
        unknown = referenced - known_machines
        if unknown:
            raise ValueError(f"Unknown machine references: {sorted(unknown)}")
        return self


class ScheduledOperation(BaseModel):
    """An operation placed on a machine timeline."""

    operation_id: str
    job_id: str
    machine_id: str
    sequence: int
    start: int
    end: int
    duration: int


class ScheduleMetrics(BaseModel):
    """Small set of decision-oriented schedule metrics."""

    makespan: int
    total_flow_time: int
    total_tardiness: int
    on_time_rate: float
    average_machine_utilisation: float
    machine_utilisation: dict[str, float]
    job_completion_times: dict[str, int]


class ScheduleResult(BaseModel):
    """A complete feasible schedule and its metrics."""

    scenario_name: str
    rule: str
    operations: list[ScheduledOperation]
    metrics: ScheduleMetrics


class SimulationSummary(BaseModel):
    """Monte Carlo summary for a dispatching policy."""

    rule: str
    trials: int
    variability: float
    mean_makespan: float
    p95_makespan: float
    mean_total_tardiness: float
    p95_total_tardiness: float
    mean_on_time_rate: float

