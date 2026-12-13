import subprocess
from typing import Any

from .base import ToolResult


def run_command(command: list[str], timeout: int = 120) -> ToolResult:
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )

    return ToolResult(
        success=completed.returncode == 0,
        command=command,
        stdout=completed.stdout,
        stderr=completed.stderr,
        returncode=completed.returncode,
        parsed={},
    )
