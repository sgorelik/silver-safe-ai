"""Pydantic schemas for API request/response validation.

These schemas define the API contract (per DRAFT-011) for the core workflow
endpoints.  All responses follow a consistent envelope so the frontend can
handle loading, empty, and error states uniformly.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models import ExecutionStatus, StepType, WorkflowStatus

# ── Step schemas ──────────────────────────────────────────────────────────────


class StepCreate(BaseModel):
    """Payload for creating a workflow step."""

    name: str = Field(..., min_length=1, max_length=200)
    step_type: StepType = StepType.ACTION
    config: dict[str, Any] = Field(default_factory=dict)
    order: int = Field(default=0, ge=0)


class StepResponse(BaseModel):
    """Serialised representation of a workflow step."""

    id: str
    name: str
    step_type: StepType
    config: dict[str, Any]
    order: int


# ── Workflow schemas ──────────────────────────────────────────────────────────


class WorkflowCreate(BaseModel):
    """Payload for creating a new workflow."""

    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    steps: list[StepCreate] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Workflow name must not be blank")
        return v.strip()


class WorkflowUpdate(BaseModel):
    """Payload for updating an existing workflow (partial)."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: WorkflowStatus | None = None
    steps: list[StepCreate] | None = None

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Workflow name must not be blank")
        return v.strip() if v else v


class WorkflowResponse(BaseModel):
    """Serialised representation of a workflow."""

    id: str
    name: str
    description: str
    status: WorkflowStatus
    steps: list[StepResponse]
    created_at: datetime
    updated_at: datetime


class WorkflowListResponse(BaseModel):
    """Paginated list of workflows."""

    items: list[WorkflowResponse]
    total: int


# ── Execution schemas ─────────────────────────────────────────────────────────


class ExecutionCreate(BaseModel):
    """Payload for triggering a workflow execution."""

    parameters: dict[str, Any] = Field(default_factory=dict)


class ExecutionResponse(BaseModel):
    """Serialised representation of a workflow execution."""

    id: str
    workflow_id: str
    status: ExecutionStatus
    current_step: int
    result: dict[str, Any]
    started_at: datetime
    completed_at: datetime | None


class ExecutionListResponse(BaseModel):
    """List of executions for a workflow."""

    items: list[ExecutionResponse]
    total: int


# ── Error schemas ─────────────────────────────────────────────────────────────


class ErrorResponse(BaseModel):
    """Standard error envelope returned by all endpoints on failure."""

    detail: str
    code: str = "error"
