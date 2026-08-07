"""Validation and stable ordering for FlowForge task graphs."""

from __future__ import annotations

from collections.abc import Iterable

from .model import GraphError, Task


def validate_tasks(tasks: Iterable[Task]) -> list[Task]:
    """Materialise and validate a task collection without running actions."""

    materialised = list(tasks)
    names: set[str] = set()
    for task in materialised:
        if not task.name.strip():
            raise GraphError("task name cannot be empty")
        if task.name in names:
            raise GraphError(f"duplicate task name: {task.name}")
        if not callable(task.action):
            raise GraphError(f"task action must be callable: {task.name}")
        names.add(task.name)

    for task in materialised:
        for dependency in task.dependencies:
            if dependency not in names:
                raise GraphError(
                    f"unknown dependency '{dependency}' for task '{task.name}'"
                )

    return materialised


def topological_order(tasks: Iterable[Task]) -> list[str]:
    """Return a stable dependency-respecting order or raise ``GraphError``."""

    materialised = validate_tasks(tasks)
    order_index = {task.name: index for index, task in enumerate(materialised)}
    remaining = {task.name: set(task.dependencies) for task in materialised}
    dependents = {task.name: [] for task in materialised}
    for task in materialised:
        for dependency in task.dependencies:
            dependents[dependency].append(task.name)

    ready = [task.name for task in materialised if not remaining[task.name]]
    result: list[str] = []
    while ready:
        ready.sort(key=order_index.__getitem__)
        current = ready.pop(0)
        result.append(current)
        for dependent in dependents[current]:
            remaining[dependent].remove(current)
            if not remaining[dependent]:
                ready.append(dependent)

    if len(result) != len(materialised):
        raise GraphError("task graph contains a cycle")
    return result
