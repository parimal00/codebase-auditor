from api.services.audit_service import AuditService
from api.services.github_service import GithubService
from api.services.github_audit_service import GitHubAuditService

def get_audit_service() -> AuditService:
    return AuditService()

def get_github_audit_service() -> GitHubAuditService:
    return GitHubAuditService(
        github_service=GithubService(),
        audit_service=AuditService(),
    )