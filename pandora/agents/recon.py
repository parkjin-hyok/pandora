from pathlib import Path

from ..state import Finding
from ..tools.nmap import NmapTool
from .base import Agent


class ReconAgent(Agent):
    name = "recon"

    def run(self) -> None:
        self.enforce_policy("run_recon")
        self.logger.info("[recon] starting reconnaissance")

        nmap_tool = NmapTool()

        for target in self.config.scope.allowed_targets:
            self.enforce_policy("scan_target", target)
            self.state.add_target(target)

            output_file = str(Path(self.config.runtime.workspace) / f"nmap_{target.replace('/', '_').replace(':', '_')}.xml")
            self.logger.info("[recon] scanning target=%s", target)

            result = nmap_tool.run(target=target, output_xml=output_file)
            if not result.success:
                self.logger.warning("[recon] nmap failed for %s: %s", target, result.stderr.strip())
                continue

            for host in result.parsed.get("hosts", []):
                address = host.get("address")
                if not address:
                    continue

                open_ports = [p for p in host.get("ports", []) if p.get("state") == "open"]
                self.state.add_note(f"Host {address} has {len(open_ports)} open ports")

                for port in open_ports:
                    self.state.add_finding(Finding(
                        title=f"Open port detected on {address}",
                        severity="info",
                        target=address,
                        description=f"Port {port['port']}/{port['protocol']} is open.",
                        evidence={
                            "port": port["port"],
                            "protocol": port["protocol"],
                            "service": port.get("service"),
                            "product": port.get("product"),
                            "version": port.get("version"),
                        },
                        remediation="Validate whether the service should be exposed."
                    ))

        self.logger.info("[recon] reconnaissance complete")
