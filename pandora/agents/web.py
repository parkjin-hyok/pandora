import urllib.error
import urllib.request

from ..state import Finding
from .base import Agent


class WebAgent(Agent):
    name = "web"

    def run(self) -> None:
        self.enforce_policy("run_web_checks")
        self.logger.info("[web] starting web checks")

        for target in self.config.scope.allowed_targets:
            if not target.startswith("http://") and not target.startswith("https://"):
                continue

            self.enforce_policy("web_probe", target)
            self.logger.info("[web] probing target=%s", target)

            try:
                request = urllib.request.Request(target, headers={"User-Agent": "Pandora/0.1"})
                with urllib.request.urlopen(request, timeout=10) as response:
                    body = response.read(4096).decode("utf-8", errors="ignore")
                    self.state.add_finding(Finding(
                        title=f"HTTP service reachable: {target}",
                        severity="info",
                        target=target,
                        description=f"HTTP probe succeeded with status {response.status}.",
                        evidence={
                            "status": response.status,
                            "server": response.headers.get("Server"),
                            "body_preview": body[:200],
                        },
                        remediation="Confirm this endpoint is intended to be publicly accessible."
                    ))
            except urllib.error.HTTPError as exc:
                self.state.add_note(f"HTTP probe for {target} returned HTTP {exc.code}")
            except Exception as exc:
                self.state.add_note(f"HTTP probe for {target} failed: {exc}")

        self.logger.info("[web] web checks complete")
