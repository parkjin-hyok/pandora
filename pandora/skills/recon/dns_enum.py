from __future__ import annotations

import subprocess

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class DnsEnumSkill(Skill):
    name = "dns_enum"
    description = "DNS record enumeration and zone transfer attempts"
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

        record_types = ["A", "AAAA", "MX", "NS", "TXT", "SOA", "CNAME"]

        for rtype in record_types:
            try:
                result = subprocess.run(
                    ["dig", "+short", rtype, target],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                records = [
                    line.strip()
                    for line in result.stdout.splitlines()
                    if line.strip()
                ]
                if records:
                    findings.append({
                        "type": "dns_record",
                        "record_type": rtype,
                        "domain": target,
                        "records": records,
                    })
            except Exception as exc:
                errors.append(f"DNS {rtype} lookup failed for {target} - {exc}")

        # Zone transfer attempt
        try:
            ns_result = subprocess.run(
                ["dig", "+short", "NS", target],
                capture_output=True,
                text=True,
                timeout=10,
            )
            ns_servers = [
                line.strip().rstrip(".")
                for line in ns_result.stdout.splitlines()
                if line.strip()
            ]
            for ns in ns_servers:
                zt = subprocess.run(
                    ["dig", "@", ns, target, "AXFR"],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                if "Transfer failed" not in zt.stderr and zt.stdout.strip():
                    findings.append({
                        "type": "zone_transfer",
                        "domain": target,
                        "nameserver": ns,
                        "severity": "high",
                        "evidence": zt.stdout[:500],
                    })
        except Exception as exc:
            errors.append(f"Zone transfer check failed for {target} - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=target,
            data={"record_types_checked": record_types},
            findings=findings,
            errors=errors,
        )
