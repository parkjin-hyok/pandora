import xml.etree.ElementTree as ET
from pathlib import Path

from .base import Tool, ToolResult
from .command import run_command


class NmapTool(Tool):
    name = "nmap"

    def run(self, target: str, output_xml: str = "nmap.xml", ports: str | None = None) -> ToolResult:
        command = ["nmap", "-oX", output_xml]

        if ports:
            command.extend(["-p", ports])

        command.append(target)

        result = run_command(command)
        result.parsed = self._parse_xml(output_xml)
        return result

    def _parse_xml(self, output_xml: str) -> dict:
        path = Path(output_xml)
        if not path.exists():
            return {"hosts": []}

        tree = ET.parse(path)
        root = tree.getroot()

        hosts = []
        for host in root.findall("host"):
            address = host.find("address")
            host_data = {
                "address": address.get("addr") if address is not None else None,
                "ports": [],
            }

            for port in host.findall(".//port"):
                state = port.find("state")
                service = port.find("service")

                host_data["ports"].append({
                    "port": int(port.get("portid")),
                    "protocol": port.get("protocol"),
                    "state": state.get("state") if state is not None else None,
                    "service": service.get("name") if service is not None else None,
                    "product": service.get("product") if service is not None else None,
                    "version": service.get("version") if service is not None else None,
                })

            hosts.append(host_data)

        return {"hosts": hosts}
