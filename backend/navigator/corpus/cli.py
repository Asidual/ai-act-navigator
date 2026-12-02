from pathlib import Path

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


@app.command()
def contextualize(
    model: str = typer.Option("ollama_chat/gemma4:26b", help="LiteLLM id of a local model."),
    limit: int = typer.Option(None, help="Stop after this many new contexts (for timing)."),
    out: Path = typer.Option(None, help="Contexts file (default corpus/contexts/<model>.jsonl)."),
):
    """Write a one-line context for every chunk (resumable: done ids are skipped)."""
    import time

    from navigator.corpus.build import load_chunks, load_provisions
    from navigator.corpus.contextualize import (
        append_context,
        article_texts_from,
        contexts_path,
        contextualize,
        load_contexts,
    )
    from navigator.golden.generate import litellm_complete

    corpus_dir = get_settings().corpus_dir
    out = out or contexts_path(corpus_dir, model)
    chunks = load_chunks(corpus_dir / "processed" / "chunks.jsonl")
    done = load_contexts(out, chunks)  # contexts for changed chunk texts are not "done"
    todo = [c for c in chunks if c.id not in done][:limit]
    typer.echo(f"{len(done)} up to date, {len(todo)} to write -> {out}")
    articles = article_texts_from(load_provisions(corpus_dir))
    started = time.perf_counter()
    made = contextualize(
        todo, articles, litellm_complete, model, on_result=lambda ch, c: append_context(out, ch, c)
    )
    elapsed = time.perf_counter() - started
    per = elapsed / len(made) if made else 0.0
    typer.echo(f"{len(made)} contexts in {elapsed:.0f}s ({per:.1f}s each)")
