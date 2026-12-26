from api.services.audit_service import AuditService
from api.services.github_service import GithubService
from contextlib import AsyncExitStack
from starlette.concurrency import run_in_threadpool

class GitHubAuditService:

    def __init__(
        self,
        github_service: GithubService,
        audit_service: AuditService,
    ):
        self.github_service = github_service
        self.audit_service = audit_service

    def audit(self, repository_url: str):
        with self.github_service.clone_repository(
            repository_url
        ) as project_path:
            return self.audit_service.audit(project_path)
        
    # async def stream_audit(self, repository_url: str):
    #     with self.github_service.clone_repository(repository_url) as project_path:
    #         async for event in self.audit_service.stream_audit(project_path):
    #             yield event 
                
    async def stream_audit(self, repository_url: str):
        async with AsyncExitStack() as stack:
            try:
                project_path = await self.github_service.clone_repository_async(
                    repository_url,
                    stack,
                )

                async for event in self.audit_service.stream_audit(project_path):
                    yield event
            except Exception:
                await run_in_threadpool(stack.close)