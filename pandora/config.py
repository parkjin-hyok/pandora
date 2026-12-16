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
class ApprovalConfig:
    mode: str = "interactive"
    operator_name: str | None = None
    prompt_timeout_seconds: int | None = None


@dataclass
class PandoraConfig:
    engagement: str
    scope: ScopeConfig
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    downloads: DownloadConfig = field(default_factory=DownloadConfig)
    approvals: ApprovalConfig = field(default_factory=ApprovalConfig)
    plugins: list[dict[str, str]] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


def _string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field_name} must be a list of non-empty strings")
    return [item.strip() for item in value]


def _optional_string(value: Any, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string when provided")
    return value.strip()


def _optional_positive_int(value: Any, field_name: str) -> int | None:
    if value is None:
        return None
    if not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} must be a positive integer when provided")
    return value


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
    approval_data = data.get("approvals", {}) or {}

    if not isinstance(scope_data, dict):
        raise ValueError("scope must be a YAML mapping")
    if not isinstance(runtime_data, dict):
        raise ValueError("runtime must be a YAML mapping")
    if not isinstance(download_data, dict):
        raise ValueError("downloads must be a YAML mapping")
    if not isinstance(approval_data, dict):
        raise ValueError("approvals must be a YAML mapping")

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

    approvals = ApprovalConfig(
        mode=str(approval_data.get("mode", "interactive")),
        operator_name=_optional_string(approval_data.get("operator_name"), "approvals.operator_name"),
        prompt_timeout_seconds=_optional_positive_int(approval_data.get("prompt_timeout_seconds"), "approvals.prompt_timeout_seconds"),
    )

    if approvals.mode not in {"interactive", "disabled"}:
        raise ValueError("approvals.mode must be one of: interactive, disabled")

    plugins = data.get("plugins", []) or []
    if not isinstance(plugins, list) or any(not isinstance(item, dict) for item in plugins):
        raise ValueError("plugins must be a list of mappings")

    return PandoraConfig(
        engagement=str(data.get("engagement", "unnamed-engagement")),
        scope=scope,
        runtime=runtime,
        downloads=downloads,
        approvals=approvals,
        plugins=plugins,
        raw=data,
    )
