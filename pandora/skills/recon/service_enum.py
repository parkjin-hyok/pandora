from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class ServiceEnumSkill(Skill):
    name = "service_enum"
    description = "Deep service enumeration and banner grabbing"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        port: int | None = None,
        **kwargs,
    ) -> SkillResult:
        action = "skill_service_enum"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
        )

        findings = []
        errors = []

        if port:
            try:
                result = subprocess.run(
                    ["nc", "-nv", target, str(port)],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                banner = result.stdout.strip() or result.stderr.strip()
                if banner:
                    findings.append({
                        "type": "service_banner",
                        "host": target,
                        "port": port,
                        "banner": banner,
                    })
            except Exception as exc:
                errors.append(f"Banner grab failed on {target}:{port} - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"ports_checked": [port] if port else []},
            findings=findings,
            errors=errors,
        )
