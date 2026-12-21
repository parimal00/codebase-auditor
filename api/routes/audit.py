from fastapi import APIRouter

from api.schemas.audit import AuditRequest, AuditResponse
from main import run_audit
from fastapi import APIRouter, HTTPException
from pathlib import Path
from api.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.post("/")
def audit_project(request: AuditRequest):
    result = AuditService().audit(request.project_path)
    
    return AuditResponse(
    architecture_findings=result.get("architecture_findings", []),
    quality_findings=result.get("quality_findings", []),
    security_findings=result.get("security_findings", []),
    improvement_suggestions=result.get("improvement_suggestions", []),
)