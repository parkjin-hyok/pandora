from rich.prompt import Prompt

from .dashboard import render_dashboard
from .emblem import render_emblem
from .theme import console


class PandoraTerminal:
    def __init__(self, config=None, agents=None, intelligence=None):
        self.config = config
        self.agents = agents or []
        self.intelligence = intelligence

    def startup(self) -> None:
        console.clear()
        render_emblem(console)

        intelligence_status = "[yellow]NOT CONFIGURED[/yellow]"

        if self.intelligence:
            intelligence_status = (
                "[green]CONNECTED[/green]"
                if self.intelligence.available
                else "[red]UNAVAILABLE[/red]"
            )

        render_dashboard(
            engagement=(
                self.config.engagement
                if self.config else "Not configured"
            ),
            intelligence=intelligence_status,
            agents=[agent.name for agent in self.agents],
        )

    def prompt(self) -> str:
        return Prompt.ask(
            "[bold #B58AE8]PANDORA[/bold #B58AE8]"
        )
