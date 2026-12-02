"""Command-line entry point: `navigator <group> <command>`."""

import typer

from navigator.corpus import cli as corpus_cli

app = typer.Typer(no_args_is_help=True, help="AI Act Navigator command line.")


@app.callback()
def main() -> None:
    """AI Act Navigator command line."""


app.add_typer(corpus_cli.app, name="corpus")
