"""Minimal Streamlit operations dashboard for the scheduling feasibility lab."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from job_shop_lab.data_io import ensure_demo_scenario
from job_shop_lab.models import MachineDowntime, Scenario, ScheduleResult
from job_shop_lab.scheduler import DispatchRule, build_schedule, compare_rules
from job_shop_lab.simulation import simulate_policy

DEMO_PATH = Path("data/demo.json")


def _scenario_with_controls(scenario: Scenario) -> tuple[Scenario, bool]:
    st.sidebar.header("Scheduling controls")
    add_disruption = st.sidebar.toggle("Inject machine downtime", value=False)
    if not add_disruption:
        return scenario, False

    machine = st.sidebar.selectbox("Affected machine", scenario.machines)
    start = st.sidebar.slider("Downtime starts", min_value=0, max_value=35, value=8)
    duration = st.sidebar.slider("Downtime duration", min_value=1, max_value=12, value=5)
    downtime = MachineDowntime(
        machine_id=machine,
        start=start,
        duration=duration,
        reason="Dashboard disruption scenario",
    )
    return scenario.model_copy(update={"downtimes": [*scenario.downtimes, downtime]}), True


def _metrics_frame(results: list[ScheduleResult]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Rule": result.rule.upper(),
                "Makespan": result.metrics.makespan,
                "Total tardiness": result.metrics.total_tardiness,
                "On-time rate": result.metrics.on_time_rate,
                "Average utilisation": result.metrics.average_machine_utilisation,
            }
            for result in results
        ]
    ).sort_values(["Total tardiness", "Makespan", "Rule"])


def _gantt(schedule: ScheduleResult, current_time: int) -> go.Figure:
    figure = go.Figure()
    job_ids = sorted({operation.job_id for operation in schedule.operations})
    palette = ["#2563eb", "#db2777", "#16a34a", "#ea580c", "#7c3aed", "#0891b2"]
    colours = {job_id: palette[index % len(palette)] for index, job_id in enumerate(job_ids)}

    for job_id in job_ids:
        operations = [operation for operation in schedule.operations if operation.job_id == job_id]
        figure.add_trace(
            go.Bar(
                name=job_id,
                y=[operation.machine_id for operation in operations],
                x=[operation.duration for operation in operations],
                base=[operation.start for operation in operations],
                orientation="h",
                marker_color=colours[job_id],
                text=[operation.operation_id for operation in operations],
                textposition="inside",
                customdata=[[operation.start, operation.end] for operation in operations],
                hovertemplate=(
                    "Job: %{fullData.name}<br>Machine: %{y}<br>"
                    "Start: %{customdata[0]}<br>End: %{customdata[1]}<extra></extra>"
                ),
            )
        )

    figure.update_layout(
        barmode="overlay",
        xaxis_title="Time unit",
        yaxis_title="Machine",
        height=430,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        legend={"orientation": "h", "y": 1.1},
    )
    figure.add_vline(
        x=current_time,
        line_width=2,
        line_dash="dash",
        line_color="#111827",
        annotation_text="Current time",
    )
    return figure


def _operation_status(start: int, end: int, current_time: int) -> str:
    if end <= current_time:
        return "Completed"
    if start <= current_time < end:
        return "In progress"
    return "Queued"


def main() -> None:
    st.set_page_config(page_title="Job-Shop Scheduling Lab", page_icon="🏭", layout="wide")
    st.title("Job-Shop Scheduling & Live Replanning")
    st.caption(
        "Independent feasibility prototype using deterministic dispatch rules and synthetic "
        "workshop data. Not an official UQ, DECO7381 or industry-partner deliverable."
    )

    scenario = ensure_demo_scenario(DEMO_PATH)
    controlled_scenario, disrupted = _scenario_with_controls(scenario)
    rule = DispatchRule(
        st.sidebar.selectbox(
            "Dispatching rule",
            options=[item.value for item in DispatchRule],
            index=1,
            format_func=lambda value: value.upper(),
        )
    )
    variability = st.sidebar.slider(
        "Duration variability",
        min_value=0.0,
        max_value=0.5,
        value=0.15,
        step=0.05,
    )

    schedule = build_schedule(controlled_scenario, rule)
    baseline = build_schedule(scenario, rule)
    current_time = st.sidebar.slider(
        "Current shop time",
        min_value=0,
        max_value=schedule.metrics.makespan,
        value=0,
    )
    statuses = [
        _operation_status(operation.start, operation.end, current_time)
        for operation in schedule.operations
    ]
    st.sidebar.caption(
        f"Completed: {statuses.count('Completed')} · "
        f"In progress: {statuses.count('In progress')} · Queued: {statuses.count('Queued')}"
    )

    metric_columns = st.columns(5)
    metric_columns[0].metric("Makespan", schedule.metrics.makespan)
    metric_columns[1].metric("Total tardiness", schedule.metrics.total_tardiness)
    metric_columns[2].metric("On-time rate", f"{schedule.metrics.on_time_rate:.0%}")
    metric_columns[3].metric(
        "Average utilisation", f"{schedule.metrics.average_machine_utilisation:.0%}"
    )
    delta = schedule.metrics.makespan - baseline.metrics.makespan if disrupted else 0
    metric_columns[4].metric("Disruption impact", f"{delta:+d} time units")

    st.subheader(f"{rule.value.upper()} schedule")
    st.plotly_chart(_gantt(schedule, current_time), use_container_width=True)

    with st.expander("Operation details"):
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        **operation.model_dump(),
                        "status": _operation_status(
                            operation.start,
                            operation.end,
                            current_time,
                        ),
                    }
                    for operation in schedule.operations
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )

    left, right = st.columns(2)
    with left:
        st.subheader("Dispatch-rule comparison")
        comparison = _metrics_frame(compare_rules(controlled_scenario))
        st.dataframe(
            comparison.style.format(
                {"On-time rate": "{:.0%}", "Average utilisation": "{:.0%}"}
            ),
            use_container_width=True,
            hide_index=True,
        )

    with right:
        st.subheader("Duration-risk simulation")
        summary = simulate_policy(
            controlled_scenario,
            rule,
            trials=100,
            variability=variability,
            seed=42,
        )
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Trials": summary.trials,
                        "Mean makespan": summary.mean_makespan,
                        "P95 makespan": summary.p95_makespan,
                        "Mean tardiness": summary.mean_total_tardiness,
                        "P95 tardiness": summary.p95_total_tardiness,
                        "Mean on-time rate": summary.mean_on_time_rate,
                    }
                ]
            ).style.format(
                {
                    "Mean makespan": "{:.1f}",
                    "P95 makespan": "{:.1f}",
                    "Mean tardiness": "{:.1f}",
                    "P95 tardiness": "{:.1f}",
                    "Mean on-time rate": "{:.0%}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    st.warning(
        "This prototype uses synthetic data and heuristic dispatch rules. It demonstrates "
        "technical feasibility; it does not establish optimality or production performance."
    )


if __name__ == "__main__":
    main()
