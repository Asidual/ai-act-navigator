"""Command-line entry point: `navigator <group> <command>`."""

import sys

import typer

from navigator import showcase
from navigator.answer import cli as answer_cli
from navigator.corpus import cli as corpus_cli
from navigator.eval import cli as eval_cli
from navigator.golden import cli as golden_cli
from navigator.index import cli as index_cli
from navigator.retrieval import cli as retrieval_cli

app = typer.Typer(no_args_is_help=True, help="AI Act Navigator command line.")


@app.callback()
def main() -> None:
    """AI Act Navigator command line."""
    # Windows consoles default to a legacy code page; legal texts need UTF-8 (›, ’, «»).
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


app.add_typer(corpus_cli.app, name="corpus")
app.add_typer(index_cli.app, name="index")
app.command("search")(retrieval_cli.search)
app.command("ask")(answer_cli.ask)
app.add_typer(golden_cli.app, name="golden")
app.add_typer(eval_cli.app, name="eval")
app.add_typer(showcase.app, name="showcase")
