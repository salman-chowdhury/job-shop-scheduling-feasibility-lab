"""Focused validation of scheduling, replanning, simulation and I/O."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from job_shop_lab.cli import main
from job_shop_lab.data_io import ensure_demo_scenario, load_scenario, save_scenario
from job_shop_lab.demo import build_demo_scenario
from job_shop_lab.models import JobSpec, MachineDowntime, OperationSpec, Scenario
from job_shop_lab.scheduler import DispatchRule, build_schedule, compare_rules
from job_shop_lab.simulation import simulate_policy


@pytest.fixture
def tiny_scenario() -> Scenario:
    return Scenario(
        name="Tiny workshop",
        machines=["M1"],
        jobs=[
            JobSpec(
                id="A",
                due_time=4,
                priority=1,
                operations=[OperationSpec(id="A1", machine_id="M1", duration=5, sequence=0)],
            ),
            JobSpec(
                id="B",
                due_time=2,
                priority=5,
                operations=[OperationSpec(id="B1", machine_id="M1", duration=2, sequence=0)],
            ),
        ],
    )


def _assert_feasible(scenario: Scenario, rule: DispatchRule) -> None:
    result = build_schedule(scenario, rule)
    for job in scenario.jobs:
        operations = sorted(
            (operation for operation in result.operations if operation.job_id == job.id),
            key=lambda operation: operation.sequence,
        )
        assert all(
            current.end <= following.start
            for current, following in zip(operations, operations[1:], strict=False)
        )
    for machine in scenario.machines:
        operations = sorted(
            (operation for operation in result.operations if operation.machine_id == machine),
            key=lambda operation: operation.start,
        )
        assert all(
            current.end <= following.start
            for current, following in zip(operations, operations[1:], strict=False)
        )


def test_demo_structure_is_stable() -> None:
    scenario = build_demo_scenario()
    assert len(scenario.machines) == 4
    assert len(scenario.jobs) == 6
    assert sum(len(job.operations) for job in scenario.jobs) == 21


@pytest.mark.parametrize("rule", list(DispatchRule))
def test_every_rule_produces_feasible_demo_schedule(rule: DispatchRule) -> None:
    _assert_feasible(build_demo_scenario(), rule)


def test_scheduler_is_deterministic() -> None:
    scenario = build_demo_scenario()
    first = build_schedule(scenario, DispatchRule.SPT)
    second = build_schedule(scenario, DispatchRule.SPT)
    assert first == second


def test_fcfs_selects_first_released_job(tiny_scenario: Scenario) -> None:
    result = build_schedule(tiny_scenario, DispatchRule.FCFS)
    assert result.operations[0].job_id == "A"


def test_spt_selects_shortest_ready_operation(tiny_scenario: Scenario) -> None:
    result = build_schedule(tiny_scenario, DispatchRule.SPT)
    assert result.operations[0].job_id == "B"


def test_edd_selects_earliest_due_job(tiny_scenario: Scenario) -> None:
    result = build_schedule(tiny_scenario, DispatchRule.EDD)
    assert result.operations[0].job_id == "B"


def test_priority_rule_selects_highest_priority_job(tiny_scenario: Scenario) -> None:
    result = build_schedule(tiny_scenario, DispatchRule.PRIORITY)
    assert result.operations[0].job_id == "B"


def test_metrics_match_known_tiny_schedule(tiny_scenario: Scenario) -> None:
    result = build_schedule(tiny_scenario, DispatchRule.SPT)
    assert result.metrics.makespan == 7
    assert result.metrics.total_tardiness == 3
    assert result.metrics.on_time_rate == pytest.approx(0.5)
    assert result.metrics.machine_utilisation["M1"] == pytest.approx(1.0)


def test_downtime_is_respected(tiny_scenario: Scenario) -> None:
    downtime = MachineDowntime(machine_id="M1", start=1, duration=5)
    disrupted = tiny_scenario.model_copy(update={"downtimes": [downtime]})
    result = build_schedule(disrupted, DispatchRule.SPT)
    for operation in result.operations:
        assert operation.end <= downtime.start or operation.start >= downtime.end
    baseline_makespan = build_schedule(tiny_scenario, DispatchRule.SPT).metrics.makespan
    assert result.metrics.makespan > baseline_makespan


def test_compare_rules_returns_each_rule() -> None:
    results = compare_rules(build_demo_scenario())
    assert {result.rule for result in results} == {rule.value for rule in DispatchRule}


def test_zero_variability_simulation_matches_baseline() -> None:
    scenario = build_demo_scenario()
    baseline = build_schedule(scenario, DispatchRule.SPT)
    summary = simulate_policy(scenario, DispatchRule.SPT, trials=5, variability=0.0)
    assert summary.mean_makespan == baseline.metrics.makespan
    assert summary.p95_makespan == baseline.metrics.makespan


def test_simulation_is_reproducible() -> None:
    scenario = build_demo_scenario()
    first = simulate_policy(scenario, "edd", trials=20, variability=0.2, seed=7)
    second = simulate_policy(scenario, "edd", trials=20, variability=0.2, seed=7)
    assert first == second


def test_scenario_round_trip(tmp_path) -> None:
    path = tmp_path / "scenario.json"
    scenario = build_demo_scenario()
    save_scenario(scenario, path)
    assert load_scenario(path) == scenario


def test_invalid_demo_file_is_regenerated(tmp_path) -> None:
    path = tmp_path / "demo.json"
    path.write_text("not-json", encoding="utf-8")
    scenario = ensure_demo_scenario(path)
    assert scenario == build_demo_scenario()
    assert load_scenario(path) == scenario


def test_unknown_machine_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Scenario(
            name="Invalid",
            machines=["M1"],
            jobs=[
                JobSpec(
                    id="A",
                    due_time=4,
                    operations=[
                        OperationSpec(id="A1", machine_id="MISSING", duration=1, sequence=0)
                    ],
                )
            ],
        )


def test_cli_generate_and_compare(tmp_path, capsys) -> None:
    path = tmp_path / "demo.json"
    assert main(["generate-demo", "--output", str(path)]) == 0
    assert main(["compare", "--input", str(path)]) == 0
    output = capsys.readouterr().out
    rows = json.loads(output[output.index("[") :])
    assert len(rows) == len(DispatchRule)


def test_invalid_simulation_parameters_are_rejected() -> None:
    with pytest.raises(ValueError, match="trials"):
        simulate_policy(build_demo_scenario(), "spt", trials=0)
