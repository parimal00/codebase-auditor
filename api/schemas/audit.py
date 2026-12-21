from pydantic import BaseModel

class AuditRequest(BaseModel):
    project_path: str
    
class AuditResponse(BaseModel):
    architecture_findings: list[dict]
    quality_findings: list[dict]
    security_findings: list[dict]
    improvement_suggestions: list[dict]