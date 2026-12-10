import typer

from navigator.config import get_settings


def search(
    query: str = typer.Argument(..., help="The question."),
    lang: str = typer.Option("en", help="en or it."),
    mode: str = typer.Option("hybrid_rerank", help="dense, lexical, hybrid, hybrid_rerank."),
    k: int = typer.Option(8, "-k", help="Number of passages."),
    embedder: str = typer.Option(None, help="Embedder key (default from settings)."),
    reranker: str = typer.Option(None, help="Reranker key or 'none' (default from settings)."),
    expand: bool = typer.Option(
        True, help="Follow cross-references as set in `search_expand` (hybrid_rerank)."
    ),
):
    """Search the corpus and print the top passages with timings."""
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.parent import articles_if_needed
    from navigator.retrieval.rerank import get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    rr = get_reranker(reranker or settings.reranker) if mode == "hybrid_rerank" else None
    options = settings.search_options(lang) if mode == "hybrid_rerank" else {}
    if not expand:
        options.pop("expand", None)
    with connect(settings.database_url) as conn:
        retriever = Retriever(
            conn, get_embedder(embedder or settings.embedder), rr,
            articles=articles_if_needed(settings),
        )  # fmt: skip
        result = retriever.search(query, lang, mode=mode, k=k, **options)
    for hit in result.hits:
        typer.echo(f"{hit.rank:>2}. {hit.score:8.4f}  {hit.provision_id}")
        typer.echo(f"    {hit.heading}")
        typer.echo(f"    {hit.text[:160]}")
    typer.echo("timings ms: " + ", ".join(f"{k}={v}" for k, v in result.timings_ms.items()))
