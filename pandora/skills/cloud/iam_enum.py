from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class IamEnumSkill(Skill):
    name = "iam_enum"
    description = "AWS IAM users, roles, and policies enumeration"
    risk = SkillRisk.LOW
    requires_approval = False

    def execute(
        self,
        target: str,
        context: SkillContext,
        profile: str = "default",
        **kwargs,
    ) -> SkillResult:
        findings = []
        errors = []

        try:
            result = subprocess.run(
                [
                    "aws", "iam", "list-users",
                    "--profile", profile,
                    "--output", "json",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode == 0:
                import json
                data = json.loads(result.stdout)
                users = data.get("Users", [])
                findings.append({
                    "type": "iam_users",
                    "profile": profile,
                    "count": len(users),
                    "users": [u.get("UserName") for u in users],
                })
            else:
                errors.append(f"AWS IAM enum failed: {result.stderr.strip()}")

        except FileNotFoundError:
            errors.append("aws CLI not found - install awscli")
        except Exception as exc:
            errors.append(f"IAM enum failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"profile": profile},
            findings=findings,
            errors=errors,
        )
