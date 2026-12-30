from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class SmbEnumSkill(Skill):
    name = "smb_enum"
    description = "SMB share and permission enumeration"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        username: str = "",
        password: str = "",
        **kwargs,
    ) -> SkillResult:
        action = "skill_smb_enum"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )

        findings = []
        errors = []

        try:
            auth = f"{username}:{password}" if username else ""
            result = subprocess.run(
                [
                    "netexec", "smb", target,
                    "-u", username or "",
                    "-p", password or "",
                    "--shares",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode == 0:
                for line in result.stdout.splitlines():
                    if "READ" in line or "WRITE" in line:
                        findings.append({
                            "type": "smb_share",
                            "target": target,
                            "detail": line.strip(),
                        })

                if not findings:
                    findings.append({
                        "type": "smb_accessible",
                        "target": target,
                        "note": "SMB responded but no shares enumerated",
                    })
            else:
                errors.append(f"netexec smb failed: {result.stderr.strip()}")

        except FileNotFoundError:
            errors.append("netexec not found - install NetExec")
        except Exception as exc:
            errors.append(f"SMB enumeration failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={},
            findings=findings,
            errors=errors,
        )