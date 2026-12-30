from __future__ import annotations

from ...tools.nmap import NmapTool
from ..base import Skill, SkillContext, SkillResult, SkillRisk


class PortScanSkill(Skill):
    name = "port_scan"
    description = "TCP/UDP port scanning with service detection via Nmap"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    def execute(
        self,
        target: str,
        context: SkillContext,
        ports: str | None = None,
        scan_type: str = "syn",
        **kwargs,
    ) -> SkillResult:
        action = "skill_port_scan"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )

        nmap = NmapTool()
        output_xml = str(
            context.workspace.exports / f"nmap_{target.replace('/', '_').replace(':', '_')}.xml"
        )

        result = nmap.run(target=target, output_xml=output_xml, ports=ports)

        findings = []
        for host in result.parsed.get("hosts", []):
            address = host.get("address")
            for port in host.get("ports", []):
                if port.get("state") == "open":
                    findings.append({
                        "type": "open_port",
                        "host": address,
                        "port": port["port"],
                        "protocol": port["protocol"],
                        "service": port.get("service"),
                        "product": port.get("product"),
                        "version": port.get("version"),
                    })

        return SkillResult(
            success=result.success,
            skill_name=self.name,
            target=target,
            data=result.parsed,
            findings=findings,
            errors=[result.stderr] if result.stderr else [],
            raw_output=result.stdout,
        )