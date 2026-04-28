"""Business logic for workflow management.

All mutations and queries go through this service so that the route layer stays
thin.  Validation beyond schema-level checks (e.g. state-machine transitions)
lives here.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.database import InMemoryStore
from app.models import (
    Execution,
    ExecutionStatus,
    Workflow,
    WorkflowStatus,
    WorkflowStep,
)
from app.schemas import (
    ExecutionCreate,
    StepCreate,
    WorkflowCreate,
    WorkflowUpdate,
)


class WorkflowNotFoundError(Exception):
    """Raised when a workflow cannot be found."""


class ExecutionNotFoundError(Exception):
    """Raised when an execution cannot be found."""


class WorkflowValidationError(Exception):
    """Raised when a workflow operation violates business rules."""


def _build_steps(step_defs: list[StepCreate]) -> list[WorkflowStep]:
    return [
        WorkflowStep(
            name=s.name,
            step_type=s.step_type,
            config=s.config,
            order=s.order,
        )
        for s in step_defs
    ]


# ── Queries ───────────────────────────────────────────────────────────────────


def list_workflows(
    db: InMemoryStore,
    *,
    status: WorkflowStatus | None = None,
    offset: int = 0,
    limit: int = 50,
) -> tuple[list[Workflow], int]:
    """Return a paginated, optionally filtered list of workflows."""
    items = list(db.workflows.values())
    if status is not None:
        items = [w for w in items if w.status == status]
    items.sort(key=lambda w: w.created_at, reverse=True)
    total = len(items)
    return items[offset : offset + limit], total


def get_workflow(db: InMemoryStore, workflow_id: str) -> Workflow:
    """Return a single workflow by ID or raise."""
    wf = db.workflows.get(workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(f"Workflow {workflow_id} not found")
    return wf


# ── Commands ──────────────────────────────────────────────────────────────────


def create_workflow(db: InMemoryStore, payload: WorkflowCreate) -> Workflow:
    """Create a new workflow in DRAFT status."""
    wf = Workflow(
        name=payload.name,
        description=payload.description,
        steps=_build_steps(payload.steps),
    )
    db.workflows[wf.id] = wf
    return wf


def update_workflow(
    db: InMemoryStore,
    workflow_id: str,
    payload: WorkflowUpdate,
) -> Workflow:
    """Partially update an existing workflow."""
    wf = get_workflow(db, workflow_id)

    if wf.status == WorkflowStatus.ARCHIVED:
        raise WorkflowValidationError("Cannot update an archived workflow")

    if payload.name is not None:
        wf.name = payload.name
    if payload.description is not None:
        wf.description = payload.description
    if payload.status is not None:
        _validate_status_transition(wf.status, payload.status)
        wf.status = payload.status
    if payload.steps is not None:
        wf.steps = _build_steps(payload.steps)

    wf.updated_at = datetime.now(timezone.utc)
    return wf


def delete_workflow(db: InMemoryStore, workflow_id: str) -> None:
    """Delete a workflow.  Active workflows must be archived first."""
    wf = get_workflow(db, workflow_id)
    if wf.status == WorkflowStatus.ACTIVE:
        raise WorkflowValidationError("Cannot delete an active workflow; archive it first")
    del db.workflows[workflow_id]


# ── Status transitions ───────────────────────────────────────────────────────

_VALID_TRANSITIONS: dict[WorkflowStatus, set[WorkflowStatus]] = {
    WorkflowStatus.DRAFT: {WorkflowStatus.ACTIVE, WorkflowStatus.ARCHIVED},
    WorkflowStatus.ACTIVE: {WorkflowStatus.ARCHIVED},
    WorkflowStatus.ARCHIVED: set(),
}


def _validate_status_transition(current: WorkflowStatus, target: WorkflowStatus) -> None:
    if target not in _VALID_TRANSITIONS.get(current, set()):
        raise WorkflowValidationError(
            f"Invalid status transition from {current.value} to {target.value}"
        )


# ── Executions ────────────────────────────────────────────────────────────────


def execute_workflow(
    db: InMemoryStore,
    workflow_id: str,
    payload: ExecutionCreate,
) -> Execution:
    """Start a new execution of a workflow."""
    wf = get_workflow(db, workflow_id)
    if wf.status != WorkflowStatus.ACTIVE:
        raise WorkflowValidationError("Only active workflows can be executed")
    if not wf.steps:
        raise WorkflowValidationError("Workflow has no steps to execute")

    execution = Execution(
        workflow_id=workflow_id,
        status=ExecutionStatus.RUNNING,
        current_step=0,
        result={"parameters": payload.parameters},
    )

    # Simulate immediate completion for the MVP.
    execution.status = ExecutionStatus.COMPLETED
    execution.current_step = len(wf.steps)
    execution.completed_at = datetime.now(timezone.utc)
    execution.result["output"] = "Workflow executed successfully"

    db.executions[execution.id] = execution
    return execution


def list_executions(
    db: InMemoryStore,
    workflow_id: str,
    *,
    offset: int = 0,
    limit: int = 50,
) -> tuple[list[Execution], int]:
    """Return executions for a given workflow."""
    # Ensure the workflow exists.
    get_workflow(db, workflow_id)

    items = [e for e in db.executions.values() if e.workflow_id == workflow_id]
    items.sort(key=lambda e: e.started_at, reverse=True)
    total = len(items)
    return items[offset : offset + limit], total


def get_execution(db: InMemoryStore, execution_id: str) -> Execution:
    """Return a single execution by ID."""
    ex = db.executions.get(execution_id)
    if ex is None:
        raise ExecutionNotFoundError(f"Execution {execution_id} not found")
    return ex
