from html import escape

from ..state import PandoraState


def render_markdown_report(state: PandoraState) -> str:
    lines = [
        "# Pandora Assessment Report",
        "",
        f"Engagement: {state.engagement}",
        "",
        "## Targets",
    ]

    for target in state.targets:
        lines.append(f"- {target}")

    lines.extend([
        "",
        "## Findings",
    ])

    for finding in state.findings:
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

    for note in state.notes:
        lines.append(f"- {note}")

    return "\n".join(lines) + "\n"


def render_html_report(state: PandoraState) -> str:
    findings = "".join(
        f"""
        <div class="finding">
            <h3>{escape(f.title)}</h3>
            <p><strong>Severity:</strong> {escape(f.severity)}</p>
            <p><strong>Target:</strong> {escape(f.target)}</p>
            <p><strong>Description:</strong> {escape(f.description)}</p>
            <p><strong>Remediation:</strong> {escape(f.remediation)}</p>
        </div>
        """
        for f in state.findings
    )

    targets = "".join(f"<li>{escape(target)}</li>" for target in state.targets)
    notes = "".join(f"<li>{escape(note)}</li>" for note in state.notes)

    return f"""<!doctype html>
<html>
<head>
    <meta charset="utf-8">
    <title>Pandora Assessment Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .finding {{ border: 1px solid #ccc; padding: 12px; margin-bottom: 12px; }}
    </style>
</head>
<body>
    <h1>Pandora Assessment Report</h1>
    <p><strong>Engagement:</strong> {escape(state.engagement)}</p>

    <h2>Targets</h2>
    <ul>{targets}</ul>

    <h2>Findings</h2>
    {findings}

    <h2>Notes</h2>
    <ul>{notes}</ul>
</body>
</html>
"""
