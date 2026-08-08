"""Dashboard runtime smoke test."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_renders_without_exception() -> None:
    app_path = Path(__file__).parents[1] / "app.py"
    app = AppTest.from_file(app_path, default_timeout=15).run()
    assert not app.exception
    assert app.title[0].value == "Job-Shop Scheduling & Live Replanning"
    assert len(app.metric) == 5

    app.toggle[0].set_value(True).run()
    assert not app.exception
    assert "time units" in app.metric[4].value
