import shutil
from pathlib import Path


class WorkspaceManager:
    def __init__(self, workspace: str):
        self.workspace = Path(workspace)
        self.downloads = self.workspace / "downloads"
        self.exports = self.workspace / "exports"
        self.reports = self.workspace / "reports"

        self.workspace.mkdir(parents=True, exist_ok=True)
        self.downloads.mkdir(parents=True, exist_ok=True)
        self.exports.mkdir(parents=True, exist_ok=True)
        self.reports.mkdir(parents=True, exist_ok=True)

    def save_text(self, relative_path: str, content: str) -> Path:
        path = self.workspace / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def save_bytes(self, relative_path: str, content: bytes) -> Path:
        path = self.workspace / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def copy_to_downloads(self, source: str, destination_name: str | None = None) -> Path:
        src = Path(source)
        if not src.exists():
            raise FileNotFoundError(f"Source file not found: {source}")

        dst_name = destination_name or src.name
        dst = self.downloads / dst_name
        shutil.copy2(src, dst)
        return dst

    def list_files(self, subdirectory: str = "") -> list[str]:
        base = self.workspace / subdirectory if subdirectory else self.workspace
        if not base.exists():
            return []
        return [str(path) for path in base.rglob("*") if path.is_file()]
