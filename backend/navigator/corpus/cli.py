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


@app.command()
def build(max_tokens: int = typer.Option(350, help="Chunk size limit (chars / 4).")):
    """Parse the raw texts and write corpus/processed/chunks.jsonl."""
    from collections import Counter

    from navigator.corpus.build import build_corpus, load_chunks

    path = build_corpus(get_settings().corpus_dir, max_tokens=max_tokens)
    chunks = load_chunks(path)
    counts = Counter((c.lang, c.kind) for c in chunks)
    typer.echo(f"{len(chunks)} chunks -> {path}")
    for (lang, kind), n in sorted(counts.items()):
        typer.echo(f"  {lang} {kind:8} {n}")
