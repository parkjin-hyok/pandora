from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class LdapEnumSkill(Skill):
    name = "ldap_enum"
    description = "LDAP directory enumeration and schema discovery"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        base_dn: str = "",
        **kwargs,
    ) -> SkillResult:
        action = "skill_ldap_enum"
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
            result = subprocess.run(
                [
                    "ldapsearch",
                    "-x",
                    "-H", f"ldap://{target}",
                    "-b", base_dn,
                    "(objectClass=*)",
                    "dn", "objectClass", "cn",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode == 0:
                entries = result.stdout.count("dn:")
                if entries > 0:
                    findings.append({
                        "type": "ldap_accessible",
                        "target": target,
                        "entry_count": entries,
                        "base_dn": base_dn,
                    })
            else:
                errors.append(f"ldapsearch failed: {result.stderr.strip()}")

        except FileNotFoundError:
            errors.append("ldapsearch not found - install ldap-utils")
        except Exception as exc:
            errors.append(f"LDAP enum failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"base_dn": base_dn},
            findings=findings,
            errors=errors,
        )