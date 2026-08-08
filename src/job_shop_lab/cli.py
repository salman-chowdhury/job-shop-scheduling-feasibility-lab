"""Command-line interface for the feasibility prototype."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from job_shop_lab.data_io import load_scenario, save_scenario, save_schedule
from job_shop_lab.demo import build_demo_scenario
from job_shop_lab.scheduler import DispatchRule, build_schedule, compare_rules
from job_shop_lab.simulation import simulate_policy


def _generate_demo(args: argparse.Namespace) -> int:
    scenario = build_demo_scenario()
    save_scenario(scenario, args.output)
    print(f"Wrote {len(scenario.jobs)} jobs and {len(scenario.machines)} machines to {args.output}")
    return 0


def _schedule(args: argparse.Namespace) -> int:
    scenario = load_scenario(args.input)
    result = build_schedule(scenario, args.rule)
    print(f"Rule: {result.rule}")
    print(f"Makespan: {result.metrics.makespan}")
    print(f"Total tardiness: {result.metrics.total_tardiness}")
    print(f"On-time rate: {result.metrics.on_time_rate:.1%}")
    if args.output:
        save_schedule(result, args.output)
        print(f"Wrote schedule to {args.output}")
    return 0


def _compare(args: argparse.Namespace) -> int:
    scenario = load_scenario(args.input)
    rows = [
        {
            "rule": result.rule,
            "makespan": result.metrics.makespan,
            "total_tardiness": result.metrics.total_tardiness,
            "on_time_rate": result.metrics.on_time_rate,
            "average_machine_utilisation": result.metrics.average_machine_utilisation,
        }
        for result in compare_rules(scenario)
    ]
    print(json.dumps(rows, indent=2))
    return 0


def _simulate(args: argparse.Namespace) -> int:
    scenario = load_scenario(args.input)
    summary = simulate_policy(
        scenario,
        args.rule,
        trials=args.trials,
        variability=args.variability,
        seed=args.seed,
    )
    print(summary.model_dump_json(indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="job-shop-lab",
        description="Job-shop scheduling and disruption-replanning feasibility prototype",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo_parser = subparsers.add_parser("generate-demo", help="Write the deterministic demo")
    demo_parser.add_argument("--output", "-o", type=Path, default=Path("data/demo.json"))
    demo_parser.set_defaults(func=_generate_demo)

    schedule_parser = subparsers.add_parser("schedule", help="Build one schedule")
    schedule_parser.add_argument("--input", "-i", type=Path, default=Path("data/demo.json"))
    schedule_parser.add_argument(
        "--rule", choices=[rule.value for rule in DispatchRule], default="spt"
    )
    schedule_parser.add_argument("--output", "-o", type=Path)
    schedule_parser.set_defaults(func=_schedule)

    compare_parser = subparsers.add_parser("compare", help="Compare all dispatch rules")
    compare_parser.add_argument("--input", "-i", type=Path, default=Path("data/demo.json"))
    compare_parser.set_defaults(func=_compare)

    simulate_parser = subparsers.add_parser("simulate", help="Run duration-variability trials")
    simulate_parser.add_argument("--input", "-i", type=Path, default=Path("data/demo.json"))
    simulate_parser.add_argument(
        "--rule", choices=[rule.value for rule in DispatchRule], default="spt"
    )
    simulate_parser.add_argument("--trials", type=int, default=100)
    simulate_parser.add_argument("--variability", type=float, default=0.15)
    simulate_parser.add_argument("--seed", type=int, default=42)
    simulate_parser.set_defaults(func=_simulate)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
