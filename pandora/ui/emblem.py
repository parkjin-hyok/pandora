from pathlib import Path

from rich.console import Console
from rich.text import Text
from rich.panel import Panel


def render_emblem(console: Console) -> None:
    """
    Render a terminal-safe emblem when an asset is available.

    Supported:
      assets/pandora-emblem.txt

    The actual large PANDORA wordmark is rendered independently,
    so the branding remains visible even without an image asset.
    """
    candidates = [
        Path("assets/pandora-emblem.txt"),
        Path(__file__).resolve().parents[2]
        / "assets"
        / "pandora-emblem.txt",
    ]

    for path in candidates:
        if path.is_file():
            artwork = path.read_text(encoding="utf-8")
            console.print(
                Panel(
                    Text(artwork, style="pandora.brand", justify="center"),
                    border_style="pandora.brand",
                    padding=(1, 2),
                )
            )
            break

    console.print()
    console.print(
        Text(
            "P A N D O R A",
            style="bold #B58AE8",
            justify="center",
        )
    )
    console.print(
        Text(
            "AUTONOMOUS SECURITY ASSESSMENT FRAMEWORK",
            style="pandora.muted",
            justify="center",
        )
    )
    console.print()
