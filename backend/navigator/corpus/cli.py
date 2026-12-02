import httpx
import typer

from navigator.config import get_settings
from navigator.corpus.sources import fetch_all

app = typer.Typer(no_args_is_help=True, help="Fetch and build the legal corpus.")


@app.command()
def fetch(update: bool = typer.Option(False, help="Accept upstream changes to raw files.")):
    """Download the official texts from Cellar into corpus/raw and write the manifest."""
    corpus_dir = get_settings().corpus_dir
    with httpx.Client() as client:
        entries = fetch_all(corpus_dir, client, update=update)
    for e in entries:
        typer.echo(f"{e.key}.{e.lang}  {e.sha256[:12]}  {e.resolved_url}")
