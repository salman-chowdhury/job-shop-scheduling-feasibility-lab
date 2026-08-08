"""Deterministic demonstration scenario."""

from __future__ import annotations

from job_shop_lab.models import JobSpec, OperationSpec, Scenario


def build_demo_scenario() -> Scenario:
    """Create a small mixed-route workshop scenario."""
    machines = ["Cutting", "Milling", "Assembly", "Inspection"]
    jobs = [
        JobSpec(
            id="J-101",
            due_time=22,
            priority=4,
            operations=[
                OperationSpec(id="J101-CUT", machine_id="Cutting", duration=4, sequence=0),
                OperationSpec(id="J101-MILL", machine_id="Milling", duration=6, sequence=1),
                OperationSpec(
                    id="J101-ASSEMBLE", machine_id="Assembly", duration=5, sequence=2
                ),
                OperationSpec(
                    id="J101-INSPECT", machine_id="Inspection", duration=2, sequence=3
                ),
            ],
        ),
        JobSpec(
            id="J-102",
            due_time=18,
            priority=5,
            operations=[
                OperationSpec(id="J102-MILL", machine_id="Milling", duration=3, sequence=0),
                OperationSpec(id="J102-CUT", machine_id="Cutting", duration=5, sequence=1),
                OperationSpec(
                    id="J102-INSPECT", machine_id="Inspection", duration=2, sequence=2
                ),
            ],
        ),
        JobSpec(
            id="J-103",
            release_time=2,
            due_time=28,
            priority=2,
            operations=[
                OperationSpec(id="J103-CUT", machine_id="Cutting", duration=6, sequence=0),
                OperationSpec(
                    id="J103-ASSEMBLE", machine_id="Assembly", duration=7, sequence=1
                ),
                OperationSpec(
                    id="J103-INSPECT", machine_id="Inspection", duration=3, sequence=2
                ),
            ],
        ),
        JobSpec(
            id="J-104",
            release_time=3,
            due_time=24,
            priority=3,
            operations=[
                OperationSpec(id="J104-MILL", machine_id="Milling", duration=7, sequence=0),
                OperationSpec(
                    id="J104-ASSEMBLE", machine_id="Assembly", duration=4, sequence=1
                ),
                OperationSpec(
                    id="J104-INSPECT", machine_id="Inspection", duration=2, sequence=2
                ),
            ],
        ),
        JobSpec(
            id="J-105",
            release_time=5,
            due_time=34,
            priority=1,
            operations=[
                OperationSpec(id="J105-CUT", machine_id="Cutting", duration=3, sequence=0),
                OperationSpec(id="J105-MILL", machine_id="Milling", duration=5, sequence=1),
                OperationSpec(
                    id="J105-ASSEMBLE", machine_id="Assembly", duration=6, sequence=2
                ),
                OperationSpec(
                    id="J105-INSPECT", machine_id="Inspection", duration=2, sequence=3
                ),
            ],
        ),
        JobSpec(
            id="J-106",
            release_time=6,
            due_time=30,
            priority=4,
            operations=[
                OperationSpec(id="J106-MILL", machine_id="Milling", duration=4, sequence=0),
                OperationSpec(id="J106-CUT", machine_id="Cutting", duration=4, sequence=1),
                OperationSpec(
                    id="J106-ASSEMBLE", machine_id="Assembly", duration=3, sequence=2
                ),
                OperationSpec(
                    id="J106-INSPECT", machine_id="Inspection", duration=2, sequence=3
                ),
            ],
        ),
    ]
    return Scenario(name="FloorSync demonstration workshop", machines=machines, jobs=jobs)

