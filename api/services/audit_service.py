from pathlib import Path

from fastapi import HTTPException

from main import run_audit


class AuditService:

    def audit(self, project_path: str):
        target_dir = Path(project_path)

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