"""Compare the published planner with the lab's general-purpose Python solver."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from job_shop_lab.models import JobSpec, MachineDowntime, OperationSpec, Scenario
from job_shop_lab.scheduler import build_schedule

SHOWCASE = Path(__file__).resolve().parents[1] / "showcase"


def test_browser_matches_lab() -> None:
    node = shutil.which("node")
    if not node:
        pytest.skip("Install Node.js 20+ to include browser parity")
    # One process for all comparisons. No network, remote service or browser required.
    script = """
        import {plan, jobs, machines, policies} from './planner.js';
        const results = [];
        for (let delay = 0; delay <= 90; delay++) {
            for (const rule of Object.keys(policies)) results.push(plan(delay, rule));
        }
        console.log(JSON.stringify({jobs, machines, results}));
    """
    output = subprocess.check_output(
        [node, "--input-type=module", "-e", script], cwd=SHOWCASE, text=True
    )
    data = json.loads(output)
    machines = data["machines"]
    jobs = [
        JobSpec(
            id=j["id"],
            due_time=j["due"],
            priority=j["priority"],
            operations=[
                OperationSpec(
                    id=f"{j['id']}-{i}", machine_id=machines[i], duration=duration, sequence=i
                )
                for i, duration in enumerate(j["minutes"])
            ],
        )
        for j in data["jobs"]
    ]
    pairs = {(p["delay"], p["rule"]) for p in data["results"]}
    assert pairs == {(d, r) for d in range(91) for r in ("edd", "spt", "priority", "fcfs")}
    assert len(data["results"]) == 364
    for run in data["results"]:
        delay = run["delay"]
        stops = [MachineDowntime(machine_id="Print", start=0, duration=delay)] if delay else []
        scenario = Scenario(
            name="Fictional print shop", machines=machines, jobs=jobs, downtimes=stops
        )
        reference = build_schedule(scenario, run["rule"])
        actual = sorted(
            (row["job"]["id"], machines[s["station"]], s["start"], s["end"])
            for row in run["orders"]
            for s in row["steps"]
        )
        expected = sorted(
            (op.job_id, op.machine_id, op.start, op.end) for op in reference.operations
        )
        assert len(actual) == 15
        assert actual == expected, (delay, run["rule"])
        assert reference.metrics.total_tardiness == run["lateMinutes"]
        assert reference.metrics.on_time_rate == run["onTime"] / len(jobs)
        assert reference.metrics.job_completion_times == {
            row["job"]["id"]: row["ready"] for row in run["orders"]
        }
