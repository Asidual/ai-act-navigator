import time
from pathlib import Path

import typer

from navigator.config import get_settings

app = typer.Typer(no_args_is_help=True, help="Load chunks into Postgres and embed them.")

EMBEDDER = typer.Option("e5-base", help="Embedder key: e5-base, bge-m3 (or hash-64 for tests).")


@app.command()
def build(
    embedder: str = EMBEDDER,
    batch_size: int = typer.Option(64),
    import_from: Path = typer.Option(
        None, help="Embeddings .npz to load first (e.g. a CI cache); only the rest is embedded."
    ),
    contexts: Path = typer.Option(
        None, help="Contexts .jsonl: also build the contextual index '<embedder>+ctx'."
    ),
):
    """Upsert corpus/processed/chunks.jsonl and embed chunks whose text changed."""
    from navigator.corpus.build import load_chunks
    from navigator.corpus.chunk import with_contexts
    from navigator.corpus.contextualize import load_contexts
    from navigator.index.build import build_contextual_index, build_index
    from navigator.index.db import (
        apply_schema,
        connect,
        delete_chunks_except,
        import_embeddings,
        upsert_chunks,
    )
    from navigator.index.embed import get_embedder

    settings = get_settings()
    chunks = load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl")
    started = time.perf_counter()
    model = get_embedder(embedder)
    loaded = time.perf_counter()
    with connect(settings.database_url) as conn:
        apply_schema(conn)
        if import_from is not None and import_from.exists():
            upsert_chunks(conn, chunks)
            removed = delete_chunks_except(conn, [c.id for c in chunks])
            typer.echo(f"{import_embeddings(conn, model.name, import_from)} embeddings imported")
            stats = build_index(conn, chunks, model, batch_size=batch_size, upsert=False)
            stats["removed"] = removed
        else:
            stats = build_index(conn, chunks, model, batch_size=batch_size)
        if contexts is not None:
            found = load_contexts(contexts, chunks)  # only contexts matching current texts
            ctx = build_contextual_index(
                conn, with_contexts(chunks, found), model, batch_size=batch_size
            )
            typer.echo(
                f"contextual index {model.name}+ctx: {len(found)} up-to-date contexts for "
                f"{len(chunks)} chunks, {ctx['embedded']} embedded"
            )
            if len(found) < len(chunks):
                typer.echo(
                    "warning: some chunks have no up-to-date context; the +ctx index mixes "
                    "plain chunks, so do not use it for the ablation until coverage is complete"
                )
    done = time.perf_counter()
    typer.echo(
        f"{stats['chunks']} chunks, {stats['embedded']} embedded, {stats['removed']} removed; "
        f"model load {loaded - started:.1f}s, indexing {done - loaded:.1f}s"
    )


@app.command("export")
def export_cmd(embedder: str = EMBEDDER, path: Path = typer.Option(...)):
    """Write the embeddings of one model to an .npz file."""
    from navigator.index.db import connect, export_embeddings

    with connect(get_settings().database_url) as conn:
        typer.echo(f"{export_embeddings(conn, embedder, path)} embeddings -> {path}")


@app.command("import")
def import_cmd(embedder: str = EMBEDDER, path: Path = typer.Option(...)):
    """Load embeddings from an .npz file (chunks must already be in the database)."""
    from navigator.index.db import connect, import_embeddings

    with connect(get_settings().database_url) as conn:
        typer.echo(f"{import_embeddings(conn, embedder, path)} embeddings <- {path}")


@app.command("export-reranker")
def export_reranker():
    """Export the reranker to ONNX (fp32) and quantize it to int8, into the models folder
    (`models_dir`, outside the repository). Needs `uv sync --extra onnx`; a few minutes."""
    from navigator.retrieval.rerank import export_onnx

    folder = export_onnx(get_settings().models_dir)
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            typer.echo(f"{path.stat().st_size / 1e6:9.1f} MB  {path.relative_to(folder)}")
    typer.echo(f"-> {folder}")
