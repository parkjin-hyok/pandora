import json
from pathlib import Path

from ..reporting.renderers import render_html_report, render_markdown_report
from .base import Agent


class ReportingAgent(Agent):
    name = "reporting"

    def run(self) -> None:
        self.enforce_policy("generate_report")
        self.logger.info("[reporting] generating report")

        report_json = self.workspace.reports / "report.json"
        report_md = self.workspace.reports / "report.md"
        report_html = self.workspace.reports / "report.html"

        report_json.write_text(json.dumps(self.state.to_dict(), indent=2))
        report_md.write_text(render_markdown_report(self.state))
        report_html.write_text(render_html_report(self.state))

        self.logger.info("[reporting] report written to %s, %s, %s", report_json, report_md, report_html)
