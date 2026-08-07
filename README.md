# FlowForge

FlowForge is a small, deterministic workflow engine. A workflow is a list of named tasks. Each task has a zero-argument Python action and may depend on other tasks.

The baseline scheduler validates the task graph, executes tasks in stable topological order, records values and formatted errors, and skips descendants of failed tasks. It has no network access, background threads, or runtime dependencies outside the Python standard library.

## Development

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
```

## Challenge contract

Extend the scheduler with durable, deterministic execution. The public API for the feature is:

```python
RetryPolicy(max_attempts: int = 1, delays: tuple[float, ...] = ())
Scheduler.run(
    tasks,
    *,
    run_id: str = "default",
    retry_policy: RetryPolicy | None = None,
    store: StateStore | None = None,
    clock: Clock | None = None,
) -> RunReport
Scheduler.resume(
    tasks,
    *,
    run_id: str,
    retry_policy: RetryPolicy | None = None,
    store: StateStore | None = None,
    clock: Clock | None = None,
) -> RunReport
```

Add `RetryPolicy`, `Clock`, `SystemClock`, `RunState`, `ExecutionEvent`, `StateStore`, `InMemoryStateStore`, and `UnknownRunError`. `max_attempts` counts total action calls and must be at least one. Delay values cannot be negative; when a retry has no configured delay, use zero seconds. A clock exposes `now() -> float` and `sleep(seconds: float) -> None`.

An `ExecutionEvent` has `task_name`, `kind`, `attempt`, `timestamp`, and optional `error` fields. Event kinds are exactly `started`, `succeeded`, `failed`, and `skipped`; a skipped task has attempt zero. A failed task is retried until it succeeds or reaches the total attempt limit. Call `clock.sleep()` between failed attempts. If a dependency fails or is skipped, its dependents are skipped without calling their actions.

When a store is provided, save the updated run state after each event is appended so an interrupted run can be resumed. `resume()` loads the requested run, raises `UnknownRunError` when it does not exist, never calls a succeeded task again, and continues failed or pending tasks whose dependencies are satisfied. Its returned report contains the complete event history. Keep graph validation before any action, synchronous execution, and no third-party runtime dependencies.
