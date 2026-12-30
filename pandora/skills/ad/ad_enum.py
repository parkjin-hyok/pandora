from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class AdEnumSkill(Skill):
    name = "ad_enum"
    description = "Active Directory user/group/computer enumeration via LDAP"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        domain: str | None = None,
        username: str | None = None,
        password: str | None = None,
        **kwargs,
    ) -> SkillResult:
        action = "skill_ad_enum"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )

        findings = []
        errors = []

        # LDAP anonymous bind check
        try:
            result = subprocess.run(
                [
                    "ldapsearch",
                    "-x",
                    "-H", f"ldap://{target}",
                    "-b", domain or "",
                    "(objectClass=*)",
                    "dn",
                ],
                capture_output=True,
                text=True,
                timeout=20,
            )
            if result.returncode == 0 and result.stdout.strip():
                entries = [
                    line.strip()
                    for line in result.stdout.splitlines()
                    if line.startswith("dn:")
                ]
                findings.append({
                    "type": "ldap_anonymous_bind",
                    "target": target,
                    "entry_count": len(entries),
                    "severity": "high",
                    "evidence": entries[:10],
                })
        except FileNotFoundError:
            errors.append("ldapsearch not found - install ldap-utils")
        except Exception as exc:
            errors.append(f"LDAP enumeration failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"domain": domain},
            findings=findings,
            errors=errors,
        )