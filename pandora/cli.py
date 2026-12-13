import argparse
import sys

from rich.console import Console

from .config import load_config
from .core.workspace import WorkspaceManager
from .orchestrator import Orchestrator


console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pandora",
        description="Pandora - Multi-Agent Penetration Testing Framework"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run an engagement")
    run_parser.add_argument("--config", required=True, help="Path to YAML config")

    validate_parser = subparsers.add_parser("validate", help="Validate config and policy")
    validate_parser.add_argument("--config", required=True, help="Path to YAML config")

    workspace_parser = subparsers.add_parser("workspace", help="Inspect workspace files")
    workspace_parser.add_argument("--config", required=True, help="Path to YAML config")
    workspace_parser.add_argument("--subdirectory", default="", help="Optional workspace subdirectory")

    return parser


def cmd_run(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
        orchestrator = Orchestrator(config)
        orchestrator.run()
        return 0
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
        console.print(f"[green]Config OK[/green]: {config.engagement}")
        console.print(f"Allowed targets: {config.scope.allowed_targets}")
        console.print(f"Allowed agents: {config.scope.allowed_agents}")
        return 0
    except Exception as exc:
        console.print(f"[red]Validation failed:[/red] {exc}")
        return 1


def cmd_workspace(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
        workspace = WorkspaceManager(config.runtime.workspace)
        files = workspace.list_files(args.subdirectory)
        for file in files:
            console.print(file)
        return 0
    except Exception as exc:
        console.print(f"[red]Workspace inspection failed:[/red] {exc}")
        return 1


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "run":
        sys.exit(cmd_run(args))
    elif args.command == "validate":
        sys.exit(cmd_validate(args))
    elif args.command == "workspace":
        sys.exit(cmd_workspace(args))
    else:
        parser.print_help()
        sys.exit(1)
