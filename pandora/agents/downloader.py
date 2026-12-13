import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from ..state import Finding
from .base import Agent


class DownloaderAgent(Agent):
    name = "downloader"

    def run(self) -> None:
        self.enforce_policy("run_downloader")
        self.logger.info("[downloader] starting download tasks")

        urls = self.config.raw.get("downloads", {}).get("urls", []) or []

        for url in urls:
            self.enforce_policy("download_file", url)
            self._download(url)

        self.logger.info("[downloader] download tasks complete")

    def _download(self, url: str) -> None:
        parsed = urlparse(url)
        filename = Path(parsed.path).name or "downloaded_file"

        destination = self.workspace.downloads / filename
        self.logger.info("[downloader] downloading %s -> %s", url, destination)

        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Pandora/0.1"})
            with urllib.request.urlopen(request, timeout=30) as response:
                content = response.read()
                destination.write_bytes(content)

            self.state.add_finding(Finding(
                title=f"File downloaded: {filename}",
                severity="info",
                target=url,
                description=f"Downloaded file to {destination}",
                evidence={
                    "url": url,
                    "path": str(destination),
                    "size": len(content),
                },
                remediation="Validate that downloaded files are expected and safe."
            ))
        except Exception as exc:
            self.state.add_note(f"Download failed for {url}: {exc}")
