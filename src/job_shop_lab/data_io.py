"""JSON input/output for reproducible scheduling scenarios and results."""

from __future__ import annotations

from pathlib import Path

from job_shop_lab.demo import build_demo_scenario
from job_shop_lab.models import Scenario, ScheduleResult


def load_scenario(path: str | Path) -> Scenario:
    """Load and validate a scenario JSON file."""
    return Scenario.model_validate_json(Path(path).read_text(encoding="utf-8"))


def save_scenario(scenario: Scenario, path: str | Path) -> None:
    """Write a validated scenario as human-readable JSON."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(scenario.model_dump_json(indent=2) + "\n", encoding="utf-8")


def save_schedule(schedule: ScheduleResult, path: str | Path) -> None:
    """Write a schedule and metrics as JSON."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(schedule.model_dump_json(indent=2) + "\n", encoding="utf-8")


def ensure_demo_scenario(path: str | Path) -> Scenario:
    """Load the bundled demo or regenerate it if absent or invalid."""
    target = Path(path)
    try:
        return load_scenario(target)
    except (OSError, ValueError):
        scenario = build_demo_scenario()
        save_scenario(scenario, target)
        return scenario

