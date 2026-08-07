"""Synchronous one-shot execution for the baseline FlowForge package."""

from __future__ import annotations

from collections.abc import Iterable

from .graph import topological_order, validate_tasks
from .model import RunReport, Task, TaskStatus


def format_error(error: Exception) -> str:
    return f"{type(error).__name__}: {error}"


class Scheduler:
    """Execute a validated task graph once in stable topological order."""

    def run(self, tasks: Iterable[Task]) -> RunReport:
        materialised = validate_tasks(tasks)
        order = topological_order(materialised)
        by_name = {task.name: task for task in materialised}
        statuses = {task.name: TaskStatus.PENDING for task in materialised}
        results = {}
        errors = {}

        for name in order:
            task = by_name[name]
            if any(
                statuses[dependency] is not TaskStatus.SUCCEEDED
                for dependency in task.dependencies
            ):
                statuses[name] = TaskStatus.SKIPPED
                continue

            try:
                results[name] = task.action()
            except Exception as error:
                statuses[name] = TaskStatus.FAILED
                errors[name] = format_error(error)
            else:
                statuses[name] = TaskStatus.SUCCEEDED

        return RunReport(statuses=statuses, results=results, errors=errors)
