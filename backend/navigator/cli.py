"""Command-line entry point: `navigator <group> <command>`."""

import typer

app = typer.Typer(no_args_is_help=True, help="AI Act Navigator command line.")


@app.callback()
def main() -> None:
    """AI Act Navigator command line."""
