from pathlib import Path

from fastapi import HTTPException

from main import run_audit, stream_codebase_analysis


class AuditService:
    def audit(self, target_dir: Path):

        if not target_dir.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Project path not found: {target_dir}",
            )

        if not target_dir.is_dir():
            raise HTTPException(
                status_code=400,
                detail=f"Project path is not a directory: {target_dir}",
            )

        return run_audit(target_dir)
    
    async def stream_audit(self, target_dir: Path):
        if not target_dir.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Project path not found: {target_dir}",
            )

        if not target_dir.is_dir():
            raise HTTPException(
                status_code=400,
                detail=f"Project path is not a directory: {target_dir}",
            )

        async for event in stream_codebase_analysis(
            target_dir,
            "Perform a comprehensive codebase audit.",
        ):
            yield event