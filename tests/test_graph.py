import pytest

from flowforge.graph import topological_order
from flowforge.model import GraphError, Task


def test_topological_order_keeps_stable_order_for_ready_tasks():
    tasks = [
        Task("fetch", lambda: None),
        Task("parse", lambda: None, ("fetch",)),
        Task("index", lambda: None, ("fetch",)),
    ]

    assert topological_order(tasks) == ["fetch", "parse", "index"]


def test_unknown_dependency_is_rejected():
    with pytest.raises(GraphError, match="unknown dependency"):
        topological_order([Task("parse", lambda: None, ("fetch",))])


def test_duplicate_task_name_is_rejected():
    with pytest.raises(GraphError, match="duplicate task name"):
        topological_order([
            Task("fetch", lambda: None),
            Task("fetch", lambda: None),
        ])


def test_empty_task_name_is_rejected():
    with pytest.raises(GraphError, match="task name cannot be empty"):
        topological_order([Task("", lambda: None)])


def test_cycle_is_rejected():
    with pytest.raises(GraphError, match="cycle"):
        topological_order([
            Task("a", lambda: None, ("b",)),
            Task("b", lambda: None, ("a",)),
        ])
