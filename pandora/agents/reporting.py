import json
from pathlib import Path

from .base import Agent


class ReportingAgent(Agent):
    name = "reporting"

    def run(self) -> None:
        self.enforce_policy("generate_report")
        self.logger.info("[reporting] generating report")

        workspace = Path(self.config.runtime.workspace)
        workspace.mkdir(parents=True, exist_ok=True)

        report_path = workspace / "report.json"
        report_path.write_text(json.dumps(self.state.to_dict(), indent=2))

        markdown_path = workspace / "report.md"
        markdown_path.write_text(self._render_markdown())

        self.logger.info("[reporting] report written to %s and %s", report_path, markdown_path)

    def _render_markdown(self) -> str:
        lines = [
            f"# Pandora Assessment Report",
            "",
            f"Engagement: {self.state.engagement}",
            "",
            "## Targets",
        ]

        for target in self.state.targets:
            lines.append(f"- {target}")

        lines.extend([
            "",
            "## Findings",
        ])

        for finding in self.state.findings:
            lines.extend([
                f"### {finding.title}",
                f"- Severity: {finding.severity}",
                f"- Target: {finding.target}",
                f"- Description: {finding.description}",
                f"- Remediation: {finding.remediation}",
                "",
            ])

        lines.extend([
            "## Notes",
        ])

        for note in self.state.notes:
            lines.append(f"- {note}")

        return "\n".join(lines) + "\n"
