from fastapi import APIRouter,Depends, HTTPException

from api.schemas.audit import AuditRequest, AuditResponse, GitHubAuditRequest
from main import run_audit
from fastapi import APIRouter, HTTPException
from pathlib import Path
from api.services.audit_service import AuditService
from api.services.github_service import GithubService
from fastapi.concurrency import run_in_threadpool
from api.dependencies import get_github_audit_service
from api.services.github_audit_service import GitHubAuditService

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.post("/")
def audit_project(request: AuditRequest):
    result = AuditService().audit(Path(request.project_path))
    
    return AuditResponse(
    architecture_findings=result.get("architecture_findings", []),
    quality_findings=result.get("quality_findings", []),
    security_findings=result.get("security_findings", []),
    improvement_suggestions=result.get("improvement_suggestions", []),
)

@router.post("/github", response_model=AuditResponse)
async def audit_github(
    request: GitHubAuditRequest,
    github_audit_service: GitHubAuditService = Depends(
        get_github_audit_service
    ),
):
    result = await run_in_threadpool(
        github_audit_service.audit,
        str(request.repository_url),
    )

    return AuditResponse(
        architecture_findings=result.get("architecture_findings", []),
        quality_findings=result.get("quality_findings", []),
        security_findings=result.get("security_findings", []),
        improvement_suggestions=result.get("improvement_suggestions", []),
    )