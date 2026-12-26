from fastapi import APIRouter,Depends,Request, HTTPException

from api.schemas.audit import AuditRequest, AuditResponse, GitHubAuditRequest
from main import run_audit
from fastapi import APIRouter, HTTPException
from pathlib import Path
from api.services.audit_service import AuditService
from api.services.github_service import GithubService
from fastapi.concurrency import run_in_threadpool
from api.dependencies import get_github_audit_service
from api.services.github_audit_service import GitHubAuditService
from fastapi.responses import StreamingResponse
import asyncio
import json
router = APIRouter(prefix="/audit", tags=["Audit"])
from contextlib import aclosing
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
    
@router.post("/github/stream")
async def audit_github_stream(
    http_request: Request,
    request: GitHubAuditRequest,
    github_audit_service: GitHubAuditService = Depends(
        get_github_audit_service
    ),
):

    async def event_generator():
        async with aclosing(
            github_audit_service.stream_audit(
                str(request.repository_url)
            )
        ) as audit_stream:

            async for event in audit_stream:
                yield (
                    f"event: {event['event']}\n"
                    f"data: {json.dumps(event['data'])}\n\n"
                )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )
