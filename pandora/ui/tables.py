from rich.table import Table


def create_table(title: str, columns: list[str]) -> Table:
    table = Table(
        title=title,
        title_style="pandora.brand",
        header_style="bold bright_white",
        border_style="pandora.muted",
        expand=True,
    )

    for column in columns:
        table.add_column(column)

    return table
