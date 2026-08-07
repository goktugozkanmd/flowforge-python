import pytest

from flowforge.model import GraphError, Task, TaskStatus
from flowforge.scheduler import Scheduler


def test_scheduler_runs_dependencies_before_dependents_and_returns_results():
    calls = []
    tasks = [
        Task("fetch", lambda: calls.append("fetch") or {"rows": 2}),
        Task(
            "parse",
            lambda: calls.append("parse") or ["a", "b"],
            ("fetch",),
        ),
    ]

    report = Scheduler().run(tasks)

    assert calls == ["fetch", "parse"]
    assert report.statuses == {
        "fetch": TaskStatus.SUCCEEDED,
        "parse": TaskStatus.SUCCEEDED,
    }
    assert report.results["fetch"] == {"rows": 2}
    assert report.results["parse"] == ["a", "b"]


def test_scheduler_captures_failure_skips_descendants_and_runs_independent_tasks():
    calls = []

    def fail():
        calls.append("fetch")
        raise ValueError("bad source")

    tasks = [
        Task("fetch", fail),
        Task("parse", lambda: calls.append("parse"), ("fetch",)),
        Task("notify", lambda: calls.append("notify")),
    ]

    report = Scheduler().run(tasks)

    assert calls == ["fetch", "notify"]
    assert report.statuses["fetch"] is TaskStatus.FAILED
    assert report.statuses["parse"] is TaskStatus.SKIPPED
    assert report.statuses["notify"] is TaskStatus.SUCCEEDED
    assert report.errors["fetch"] == "ValueError: bad source"


def test_scheduler_validates_before_running_any_action():
    calls = []

    with pytest.raises(GraphError, match="cycle"):
        Scheduler().run([
            Task("a", lambda: calls.append("a"), ("b",)),
            Task("b", lambda: calls.append("b"), ("a",)),
        ])

    assert calls == []
