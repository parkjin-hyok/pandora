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
    high_risk_actions: list[str] = field(default_factory=list)


@dataclass
class RuntimeConfig:
    workspace: str = "workspace"
    log_dir: str = "logs"
    verbose: bool = False
    state_backend: str = "json"
    sqlite_path: str = "workspace/pandora.db"


@dataclass
class DownloadConfig:
    enabled: bool = True
    destination: str = "downloads"


@dataclass
class PandoraConfig:
    engagement: str
    scope: ScopeConfig
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    downloads: DownloadConfig = field(default_factory=DownloadConfig)
    plugins: list[dict[str, str]] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


def _string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field_name} must be a list of non-empty strings")
    return [item.strip() for item in value]


def load_config(path: str) -> PandoraConfig:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Config must be a YAML mapping")

    scope_data = data.get("scope", {}) or {}
    runtime_data = data.get("runtime", {}) or {}
    download_data = data.get("downloads", {}) or {}

    if not isinstance(scope_data, dict):
        raise ValueError("scope must be a YAML mapping")
    if not isinstance(runtime_data, dict):
        raise ValueError("runtime must be a YAML mapping")
    if not isinstance(download_data, dict):
        raise ValueError("downloads must be a YAML mapping")

    scope = ScopeConfig(
        allowed_targets=_string_list(scope_data.get("allowed_targets", []), "scope.allowed_targets"),
        blocked_targets=_string_list(scope_data.get("blocked_targets", []), "scope.blocked_targets"),
        allowed_agents=_string_list(scope_data.get("allowed_agents", []), "scope.allowed_agents"),
        forbidden_actions=_string_list(scope_data.get("forbidden_actions", []), "scope.forbidden_actions"),
        high_risk_actions=_string_list(scope_data.get("high_risk_actions", []), "scope.high_risk_actions"),
    )

    runtime = RuntimeConfig(
        workspace=str(runtime_data.get("workspace", "workspace")),
        log_dir=str(runtime_data.get("log_dir", "logs")),
        verbose=bool(runtime_data.get("verbose", False)),
        state_backend=str(runtime_data.get("state_backend", "json")),
        sqlite_path=str(runtime_data.get("sqlite_path", "workspace/pandora.db")),
    )

    downloads = DownloadConfig(
        enabled=bool(download_data.get("enabled", True)),
        destination=str(download_data.get("destination", "downloads")),
    )

    plugins = data.get("plugins", []) or []
    if not isinstance(plugins, list) or any(not isinstance(item, dict) for item in plugins):
        raise ValueError("plugins must be a list of mappings")

    return PandoraConfig(
        engagement=str(data.get("engagement", "unnamed-engagement")),
        scope=scope,
        runtime=runtime,
        downloads=downloads,
        plugins=plugins,
        raw=data,
    )
