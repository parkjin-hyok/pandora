from __future__ import annotations

import subprocess
import json

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class S3AuditSkill(Skill):
    name = "s3_audit"
    description = "S3 bucket exposure and permission analysis"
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
                    "aws", "s3api", "list-buckets",
                    "--profile", profile,
                    "--output", "json",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode == 0:
                data = json.loads(result.stdout)
                buckets = [b["Name"] for b in data.get("Buckets", [])]

                for bucket in buckets:
                    # Check public access block
                    pab = subprocess.run(
                        [
                            "aws", "s3api", "get-public-access-block",
                            "--bucket", bucket,
                            "--profile", profile,
                            "--output", "json",
                        ],
                        capture_output=True,
                        text=True,
                        timeout=15,
                    )

                    if pab.returncode != 0:
                        findings.append({
                            "type": "s3_no_public_access_block",
                            "bucket": bucket,
                            "severity": "medium",
                        })

                    # Check bucket policy
                    policy = subprocess.run(
                        [
                            "aws", "s3api", "get-bucket-policy",
                            "--bucket", bucket,
                            "--profile", profile,
                            "--output", "json",
                        ],
                        capture_output=True,
                        text=True,
                        timeout=15,
                    )

                    if policy.returncode == 0:
                        policy_data = json.loads(policy.stdout)
                        if "Principal\": \"*" in policy_data.get("Policy", ""):
                            findings.append({
                                "type": "s3_public_policy",
                                "bucket": bucket,
                                "severity": "high",
                            })

                findings.append({
                    "type": "s3_buckets",
                    "count": len(buckets),
                    "buckets": buckets,
                })
            else:
                errors.append(f"S3 list failed: {result.stderr.strip()}")

        except FileNotFoundError:
            errors.append("aws CLI not found - install awscli")
        except Exception as exc:
            errors.append(f"S3 audit failed - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"profile": profile},
            findings=findings,
            errors=errors,
        )
