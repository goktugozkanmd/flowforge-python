"""Core immutable task and baseline report models."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable

TaskAction = Callable[[], Any]


class GraphError(ValueError):
    """Raised when a workflow graph cannot be executed safely."""


class TaskStatus(Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass(frozen=True, slots=True)
class Task:
    """A named synchronous action and the tasks that must precede it."""

    name: str
    action: TaskAction
    dependencies: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "dependencies", tuple(self.dependencies))


@dataclass(slots=True)
class RunReport:
    """The outcome of one baseline scheduler run."""

    statuses: dict[str, TaskStatus] = field(default_factory=dict)
    results: dict[str, Any] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)
