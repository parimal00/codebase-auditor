
import re
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse
from contextlib import AsyncExitStack
from starlette.concurrency import run_in_threadpool

class GithubService:

    CLONE_TIMEOUT = 120

    def validate_repository_url(self, repository_url: str) -> str:
        parsed_url = urlparse(repository_url)

        if parsed_url.scheme != "https":
            raise ValueError("Only HTTPS GitHub URLs are supported.")

        if parsed_url.hostname != "github.com":
            raise ValueError("Only GitHub repositories are supported.")

        if parsed_url.port is not None or parsed_url.username:
            raise ValueError("Custom ports and credentials are not allowed.")

        if parsed_url.query or parsed_url.fragment:
            raise ValueError("Query parameters and fragments are not allowed.")

        path = parsed_url.path.strip("/")

        # Accept owner/repository or owner/repository.git
        match = re.fullmatch(
            r"([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?",
            path,
        )

        if not match:
            raise ValueError("Invalid GitHub repository URL.")

        owner, repository = match.groups()

        return f"https://github.com/{owner}/{repository}.git"

    @contextmanager
    def clone_repository(self, repository_url: str):
        validated_url = self.validate_repository_url(repository_url)

        with tempfile.TemporaryDirectory(prefix="code-auditor-") as temp_dir:
            project_path = Path(temp_dir) / "repository"

            try:
                subprocess.run(
                    [
                        "git",
                        "clone",
                        "--depth", "1",
                        "--no-recurse-submodules",
                        validated_url,
                        str(project_path),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=self.CLONE_TIMEOUT,
                    env={
                        "PATH": "/usr/bin:/usr/local/bin:/bin",
                        "GIT_TERMINAL_PROMPT": "0",
                        "GIT_CONFIG_NOSYSTEM": "1",
                    },
                )

                yield project_path

            except subprocess.TimeoutExpired:
                raise RuntimeError("Repository cloning timed out.")

            except subprocess.CalledProcessError as exc:
                raise RuntimeError(
                    f"Failed to clone repository: {exc.stderr[-1000:]}"
                )

    async def clone_repository_async(
        self,
        repository_url: str,
        stack: AsyncExitStack,
)   :
        clone_context = self.clone_repository(repository_url)

        project_path = await run_in_threadpool(
            stack.enter_context,
            clone_context,
        )

        return project_path