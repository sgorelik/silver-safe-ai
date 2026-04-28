"""Workflow API routes.

All endpoints conform to the contract defined in DRAFT-011.  Responses use
consistent envelope schemas so the frontend can rely on a uniform shape for
loading / error / empty states.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.database import store
from app.models import WorkflowStatus
from app.schemas import (
    ErrorResponse,
    ExecutionCreate,
    ExecutionListResponse,
    ExecutionResponse,
    WorkflowCreate,
    WorkflowListResponse,
    WorkflowResponse,
    WorkflowUpdate,
)
from app.services.workflow_service import (
    ExecutionNotFoundError,
    WorkflowNotFoundError,
    WorkflowValidationError,
    create_workflow,
    delete_workflow,
    execute_workflow,
    get_execution,
    get_workflow,
    list_executions,
    list_workflows,
    update_workflow,
)

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


# ── Helper ────────────────────────────────────────────────────────────────────


def _workflow_to_response(wf) -> WorkflowResponse:  # noqa: ANN001
    return WorkflowResponse(
        id=wf.id,
        name=wf.name,
        description=wf.description,
        status=wf.status,
        steps=[
            {
                "id": s.id,
                "name": s.name,
                "step_type": s.step_type,
                "config": s.config,
                "order": s.order,
            }
            for s in wf.steps
        ],
        created_at=wf.created_at,
        updated_at=wf.updated_at,
    )


def _execution_to_response(ex) -> ExecutionResponse:  # noqa: ANN001
    return ExecutionResponse(
        id=ex.id,
        workflow_id=ex.workflow_id,
        status=ex.status,
        current_step=ex.current_step,
        result=ex.result,
        started_at=ex.started_at,
        completed_at=ex.completed_at,
    )


# ── Workflow CRUD ─────────────────────────────────────────────────────────────


@router.get("", response_model=WorkflowListResponse)
def api_list_workflows(
    status: WorkflowStatus | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> WorkflowListResponse:
    """List workflows with optional status filter and pagination."""
    items, total = list_workflows(store, status=status, offset=offset, limit=limit)
    return WorkflowListResponse(
        items=[_workflow_to_response(w) for w in items],
        total=total,
    )


@router.post("", response_model=WorkflowResponse, status_code=201)
def api_create_workflow(payload: WorkflowCreate) -> WorkflowResponse:
    """Create a new workflow."""
    wf = create_workflow(store, payload)
    return _workflow_to_response(wf)


@router.get(
    "/{workflow_id}",
    response_model=WorkflowResponse,
    responses={404: {"model": ErrorResponse}},
)
def api_get_workflow(workflow_id: str) -> WorkflowResponse:
    """Get a single workflow by ID."""
    try:
        wf = get_workflow(store, workflow_id)
    except WorkflowNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _workflow_to_response(wf)


@router.put(
    "/{workflow_id}",
    response_model=WorkflowResponse,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def api_update_workflow(workflow_id: str, payload: WorkflowUpdate) -> WorkflowResponse:
    """Update an existing workflow (partial update)."""
    try:
        wf = update_workflow(store, workflow_id, payload)
    except WorkflowNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WorkflowValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _workflow_to_response(wf)


@router.delete(
    "/{workflow_id}",
    status_code=204,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def api_delete_workflow(workflow_id: str) -> None:
    """Delete a workflow."""
    try:
        delete_workflow(store, workflow_id)
    except WorkflowNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WorkflowValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


# ── Execution endpoints ──────────────────────────────────────────────────────


@router.post(
    "/{workflow_id}/execute",
    response_model=ExecutionResponse,
    status_code=201,
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def api_execute_workflow(
    workflow_id: str,
    payload: ExecutionCreate | None = None,
) -> ExecutionResponse:
    """Trigger a new execution of a workflow."""
    if payload is None:
        payload = ExecutionCreate()
    try:
        ex = execute_workflow(store, workflow_id, payload)
    except WorkflowNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WorkflowValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _execution_to_response(ex)


@router.get(
    "/{workflow_id}/executions",
    response_model=ExecutionListResponse,
    responses={404: {"model": ErrorResponse}},
)
def api_list_executions(
    workflow_id: str,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> ExecutionListResponse:
    """List executions for a workflow."""
    try:
        items, total = list_executions(store, workflow_id, offset=offset, limit=limit)
    except WorkflowNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ExecutionListResponse(
        items=[_execution_to_response(e) for e in items],
        total=total,
    )


# ── Standalone execution lookup ──────────────────────────────────────────────

execution_router = APIRouter(prefix="/api/executions", tags=["executions"])


@execution_router.get(
    "/{execution_id}",
    response_model=ExecutionResponse,
    responses={404: {"model": ErrorResponse}},
)
def api_get_execution(execution_id: str) -> ExecutionResponse:
    """Get a single execution by ID."""
    try:
        ex = get_execution(store, execution_id)
    except ExecutionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _execution_to_response(ex)
