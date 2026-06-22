from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import requests
from fastapi import HTTPException, status

from app.core.config import settings


@dataclass(frozen=True)
class WorkflowConfig:
    name: str
    owner: str
    repo: str
    workflow_id: str
    default_ref: str

    @property
    def repository(self) -> str:
        return f"{self.owner}/{self.repo}"


def _github_headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def get_workflow_targets() -> dict[str, WorkflowConfig]:
    targets: dict[str, WorkflowConfig] = {}
    raw_targets = (settings.GITHUB_WORKFLOW_TARGETS or "").strip()

    if not raw_targets:
        return targets

    for item in raw_targets.split(","):
        item = item.strip()
        if not item:
            continue

        try:
            name, config = item.split("=", 1)
            repository, workflow_id, default_ref = config.split(":", 2)
            owner, repo = repository.split("/", 1)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="GITHUB_WORKFLOW_TARGETS tiene un formato invalido",
            ) from exc

        targets[name.strip()] = WorkflowConfig(
            name=name.strip(),
            owner=owner.strip(),
            repo=repo.strip(),
            workflow_id=workflow_id.strip(),
            default_ref=default_ref.strip(),
        )

    return targets


def _resolve_workflow_id(target: WorkflowConfig, token: str) -> str:
    workflow_ref = target.workflow_id
    if workflow_ref.isdigit() or workflow_ref.endswith((".yml", ".yaml")):
        return workflow_ref

    url = f"https://api.github.com/repos/{target.owner}/{target.repo}/actions/workflows"
    response = requests.get(url, headers=_github_headers(token), timeout=20)
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail="No se pudo listar workflows de GitHub",
        )

    workflows = response.json().get("workflows", [])
    normalized_ref = workflow_ref.strip().lower()
    for workflow in workflows:
        name = str(workflow.get("name", "")).strip().lower()
        path = str(workflow.get("path", "")).replace("\\", "/").lower()
        filename = path.rsplit("/", 1)[-1]
        if normalized_ref in {name, filename}:
            return str(workflow["id"])

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No se encontro el workflow '{workflow_ref}' en {target.repository}",
    )


def _get_target(target_name: str) -> WorkflowConfig:
    targets = get_workflow_targets()
    target = targets.get(target_name)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow target no configurado",
        )
    return target


def _get_token() -> str:
    token = settings.GITHUB_ACTIONS_TOKEN
    if not token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GITHUB_ACTIONS_TOKEN no esta configurado en el backend",
        )
    return token


def _run_payload(run: dict[str, Any] | None) -> dict[str, Any]:
    if not run:
        return {"status": "not_found"}

    return {
        "id": run.get("id"),
        "status": run.get("status"),
        "conclusion": run.get("conclusion"),
        "name": run.get("name"),
        "branch": run.get("head_branch"),
        "html_url": run.get("html_url"),
        "created_at": run.get("created_at"),
        "updated_at": run.get("updated_at"),
    }


def get_latest_workflow_run(target_name: str) -> dict[str, Any]:
    token = _get_token()
    target = _get_target(target_name)
    workflow_id = quote(_resolve_workflow_id(target, token), safe="")
    url = (
        f"https://api.github.com/repos/{target.owner}/{target.repo}"
        f"/actions/workflows/{workflow_id}/runs"
    )
    response = requests.get(
        url,
        headers=_github_headers(token),
        params={"branch": target.default_ref, "per_page": 1},
        timeout=20,
    )
    if response.status_code != 200:
        detail = "No se pudo consultar el estado del workflow"
        try:
            detail = response.json().get("message") or detail
        except ValueError:
            pass
        raise HTTPException(status_code=response.status_code, detail=detail)

    runs = response.json().get("workflow_runs", [])
    return _run_payload(runs[0] if runs else None)


def dispatch_workflow(target_name: str, ref: str | None = None, inputs: dict[str, Any] | None = None) -> WorkflowConfig:
    token = _get_token()
    target = _get_target(target_name)

    dispatch_ref = ref or target.default_ref
    workflow_id = quote(_resolve_workflow_id(target, token), safe="")
    url = (
        f"https://api.github.com/repos/{target.owner}/{target.repo}"
        f"/actions/workflows/{workflow_id}/dispatches"
    )
    response = requests.post(
        url,
        headers=_github_headers(token),
        json={"ref": dispatch_ref, "inputs": inputs or {}},
        timeout=20,
    )

    if response.status_code != 204:
        detail = "No se pudo disparar el workflow en GitHub"
        try:
            github_detail = response.json().get("message")
            if github_detail:
                detail = github_detail
        except ValueError:
            if response.text:
                detail = response.text[:300]

        raise HTTPException(status_code=response.status_code, detail=detail)

    return WorkflowConfig(
        name=target.name,
        owner=target.owner,
        repo=target.repo,
        workflow_id=target.workflow_id,
        default_ref=dispatch_ref,
    )
