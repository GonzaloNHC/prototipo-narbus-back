from fastapi import APIRouter, Depends

from app.core.deps import check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.workflows.schemas.workflow_schema import (
    WorkflowDispatchRequest,
    WorkflowDispatchResponse,
    WorkflowRunStatus,
    WorkflowTarget,
)
from app.modules.workflows.service.github_actions_service import (
    dispatch_workflow,
    get_latest_workflow_run,
    get_workflow_targets,
)

router = APIRouter(
    prefix="/workflows",
    tags=["Workflows"],
    dependencies=[Depends(check_role([Role.ADMIN]))],
)


@router.get("/targets", response_model=list[WorkflowTarget])
def list_workflow_targets():
    return [
        WorkflowTarget(
            name=target.name,
            repository=target.repository,
            workflow=target.workflow_id,
            default_ref=target.default_ref,
        )
        for target in get_workflow_targets().values()
    ]


@router.post("/dispatch", response_model=WorkflowDispatchResponse)
def trigger_workflow(payload: WorkflowDispatchRequest):
    target = dispatch_workflow(
        target_name=payload.target,
        ref=payload.ref,
        inputs=payload.inputs,
    )
    return WorkflowDispatchResponse(
        status="queued",
        target=target.name,
        repository=target.repository,
        workflow=target.workflow_id,
        ref=target.default_ref,
    )


@router.get("/runs/latest", response_model=WorkflowRunStatus)
def get_latest_run(target: str):
    return get_latest_workflow_run(target)
