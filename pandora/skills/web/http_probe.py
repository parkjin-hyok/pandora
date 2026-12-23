from __future__ import annotations

import urllib.request
import urllib.error

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class HttpProbeSkill(Skill):
    name = "http_probe"
    description = "HTTP method testing, header analysis, and response profiling"
    risk = SkillRisk.LOW
    requires_approval = False

    def execute(
        self,
        target: str,
        context: SkillContext,
        **kwargs,
    ) -> SkillResult:
        findings = []
        errors = []

        methods = ["GET", "HEAD", "OPTIONS", "PUT", "DELETE", "TRACE"]

        for method in methods:
            try:
                req = urllib.request.Request(
                    target,
                    method=method,
                    headers={"User-Agent": "Pandora/0.1"},
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    findings.append({
                        "type": "http_method",
                        "method": method,
                        "status": resp.status,
                        "server": resp.headers.get("Server"),
                        "allowed_headers": dict(resp.headers),
                    })
            except urllib.error.HTTPError as exc:
                findings.append({
                    "type": "http_method",
                    "method": method,
                    "status": exc.code,
                })
            except Exception as exc:
                errors.append(f"{method} probe failed - {exc}")

        return SkillResult(
            success=True,
            skill_name=self.name,
            target=target,
            data={"methods_tested": methods},
            findings=findings,
            errors=errors,
        )
