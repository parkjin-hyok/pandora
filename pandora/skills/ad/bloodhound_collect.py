from __future__ import annotations

import subprocess
from pathlib import Path

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class BloodhoundCollectSkill(Skill):
    name = "bloodhound_collect"
    description = "Collect BloodHound AD graph data via SharpHound/bloodhound-python"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        domain: str,
        username: str,
        password: str,
        collection_method: str = "Default",
        **kwargs,
    ) -> SkillResult:
        action = "skill_bloodhound_collect"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )

        output_dir = context.workspace.exports / "bloodhound"
        output_dir.mkdir(parents=True, exist_ok=True)

        findings = []
        errors = []

        try:
            result = subprocess.run(
                [
                    "bloodhound-python",
                    "-d", domain,
                    "-u", username,
                    "-p", password,
                    "-dc", target,
                    "-c", collection_method,
                    "--zip",
                    "-o", str(output_dir),
                ],
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode == 0:
                zip_files = list(output_dir.glob("*.zip"))
                findings.append({
                    "type": "bloodhound_data",
                    "domain": domain,
                    "output_dir": str(output_dir),
                    "zip_files": [str(z) for z in zip_files],
                    "collection_method": collection_method,
                })
            else:
                errors.append(f"bloodhound-python failed: {result.stderr.strip()}")

        except FileNotFoundError:
            errors.append("bloodhound-python not found - install bloodhound-python")
        except Exception as exc:
            errors.append(f"BloodHound collection failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"domain": domain, "output_dir": str(output_dir)},
            findings=findings,
            errors=errors,
        )