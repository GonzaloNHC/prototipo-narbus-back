from typing import Any

from pydantic import BaseModel, Field


class WorkflowDispatchRequest(BaseModel):
    target: str = Field(..., min_length=1, max_length=50)
    ref: str | None = Field(None, max_length=100)
    inputs: dict[str, Any] | None = None


class WorkflowTarget(BaseModel):
    name: str
    repository: str
    workflow: str
    default_ref: str


class WorkflowDispatchResponse(BaseModel):
    status: str
    target: str
    repository: str
    workflow: str
    ref: str


class WorkflowRunStatus(BaseModel):
    id: int | None = None
    status: str
    conclusion: str | None = None
    name: str | None = None
    branch: str | None = None
    html_url: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
