from rich.console import Console
from rich.theme import Theme

PANDORA_THEME = Theme({
    "pandora.title": "bold bright_white",
    "pandora.brand": "bold #B58AE8",
    "pandora.muted": "#8E8998",
    "pandora.success": "bold green",
    "pandora.warning": "bold yellow",
    "pandora.error": "bold red",
    "pandora.accent": "#B58AE8",
})

console = Console(theme=PANDORA_THEME)
