from rich.panel import Panel


def info_panel(title: str, content: str) -> Panel:
    return Panel(
        content,
        title=title,
        border_style="pandora.brand",
        expand=True,
    )


def error_panel(content: str) -> Panel:
    return Panel(
        content,
        title="OPERATION ERROR",
        border_style="red",
        expand=True,
    )
