"""FlowForge: a deterministic workflow engine."""

__version__ = "0.1.0"

from .model import GraphError, RunReport, Task, TaskStatus
from .scheduler import Scheduler

__all__ = [
    "GraphError",
    "RunReport",
    "Scheduler",
    "Task",
    "TaskStatus",
    "__version__",
]
