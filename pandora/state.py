import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass
class Finding:
    title: str
    severity: str
    target: str
    description: str
    evidence: dict[str, Any] = field(default_factory=dict)
    remediation: str = ""


@dataclass
class PandoraState:
    engagement: str
    targets: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def add_target(self, target: str) -> None:
        if target not in self.targets:
            self.targets.append(target)

    def add_finding(self, finding: Finding) -> None:
        self.findings.append(finding)

    def add_note(self, note: str) -> None:
        self.notes.append(note)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save(self, path: str) -> None:
        target_path = Path(path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: str) -> "PandoraState":
        data = json.loads(Path(path).read_text())
        findings = [Finding(**item) for item in data.get("findings", [])]
        return cls(
            engagement=data.get("engagement", "unnamed-engagement"),
            targets=list(data.get("targets", [])),
            findings=findings,
            notes=list(data.get("notes", [])),
        )
