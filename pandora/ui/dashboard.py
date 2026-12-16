from rich import box
from rich.panel import Panel
from rich.table import Table

from .theme import console


def render_dashboard(
    *,
    engagement: str = "Not configured",
    intelligence: str = "DISABLED",
    agents: list[str] | None = None,
) -> None:
    agents = agents or []

    status = Table(
        box=box.SIMPLE_HEAVY,
        expand=True,
        show_header=True,
    )
    status.add_column("SUBSYSTEM", style="pandora.brand")
    status.add_column("STATUS", justify="right")

    status.add_row("Core runtime", "[green]READY[/green]")
    status.add_row("Intelligence", intelligence)
    status.add_row("Agent registry", f"{len(agents)} registered")

    agent_table = Table(
        box=box.ROUNDED,
        expand=True,
        title="REGISTERED AGENTS",
        title_style="pandora.brand",
    )
    agent_table.add_column("ID", style="pandora.muted", width=5)
    agent_table.add_column("AGENT", style="bold")
    agent_table.add_column("STATE", justify="right")

    for index, name in enumerate(agents, start=1):
        agent_table.add_row(
            f"{index:02}",
            name,
            "[green]REGISTERED[/green]",
        )

    console.print(
        Panel(
            f"[pandora.brand]ACTIVE ENGAGEMENT[/pandora.brand]\n"
            f"[bold]{engagement}[/bold]",
            border_style="pandora.brand",
            expand=True,
        )
    )
    console.print(status)
    console.print(agent_table)
    console.print(
        "[pandora.muted]PANDORA > awaiting operator command_"
    )
