from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class ScopeConfig:
    allowed_targets: list[str] = field(default_factory=list)
    blocked_targets: list[str] = field(default_factory=list)
    allowed_agents: list[str] = field(default_factory=list)
    forbidden_actions: list[str] = field(default_factory=list)


@dataclass
class RuntimeConfig:
    workspace: str = "workspace"
    log_dir: str = "logs"
    verbose: bool = False


@dataclass
class PandoraConfig:
    engagement: str
    scope: ScopeConfig
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    raw: dict[str, Any] = field(default_factory=dict)


def load_config(path: str) -> PandoraConfig:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    data = yaml.safe_load(config_path.read_text())
    if not isinstance(data, dict):
        raise ValueError("Config must be a YAML mapping")

    scope_data = data.get("scope", {}) or {}
    runtime_data = data.get("runtime", {}) or {}

    scope = ScopeConfig(
        allowed_targets=list(scope_data.get("allowed_targets", [])),
        blocked_targets=list(scope_data.get("blocked_targets", [])),
        allowed_agents=list(scope_data.get("allowed_agents", [])),
        forbidden_actions=list(scope_data.get("forbidden_actions", [])),
    )

    runtime = RuntimeConfig(
        workspace=str(runtime_data.get("workspace", "workspace")),
        log_dir=str(runtime_data.get("log_dir", "logs")),
        verbose=bool(runtime_data.get("verbose", False)),
    )

    return PandoraConfig(
        engagement=str(data.get("engagement", "unnamed-engagement")),
        scope=scope,
        runtime=runtime,
        raw=data,
    )
