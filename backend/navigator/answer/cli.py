import typer

from navigator.config import get_settings

REASONS = {
    "low_relevance": "no retrieved passage is relevant enough",
    "no_relevant_source": "the grader found no passage that answers the question",
    "model": "the model found no answer in the passages",
    "citation_check": "the answer failed the citation check twice",
}


def ask(
    question: str = typer.Argument(..., help="The question."),
    lang: str = typer.Option("en", help="en or it (corpus and answer language)."),
    candidates: int = typer.Option(50, help="Candidates per retriever before rerank."),
    threshold: float = typer.Option(None, help="Relevance gate (default from settings)."),
    grade: str = typer.Option(
        None, help="Source check: off, filter or partial (default from settings)."
    ),
):
    """Answer a question from the AI Act with citations, or abstain."""
    from navigator.answer.grade import grading_options
    from navigator.answer.graph import build_answer_graph, stream_answer
    from navigator.answer.llm import ollama_stream
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.parent import articles_if_needed
    from navigator.retrieval.rerank import get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    gate = settings.answer_threshold if threshold is None else threshold
    mode = settings.answer_grade if grade is None else grade
    if mode not in ("off", "filter", "partial") or lang not in ("en", "it"):
        raise typer.BadParameter("--grade is off, filter or partial; --lang is en or it")
    with connect(settings.database_url) as conn:
        retriever = Retriever(
            conn, get_embedder(settings.embedder), get_reranker(settings.reranker),
            articles=articles_if_needed(settings),
        )  # fmt: skip
        graph = build_answer_graph(
            retriever, ollama_stream(settings.answer_model), threshold=gate,
            k=settings.answer_passages, candidates=candidates,
            search_options=settings.search_options,
            **grading_options(mode, settings.answer_model),
        )  # fmt: skip
        result = None
        for event in stream_answer(question, lang, graph):
            if event["event"] == "token":
                typer.echo(event["text"], nl=False)
            elif event["event"] == "retry":
                typer.echo(f"\n[citation check failed: {'; '.join(event['problems'])}; retrying]")
            elif event["event"] == "graded" and event["grade"]:
                g = event["grade"]
                typer.echo(f"[sources used: {g['relevant']}, coverage: {g['coverage']}]")
            elif event["event"] == "final":
                result = event["result"]
    typer.echo("")
    if result.abstained:
        typer.echo(result.answer)
        typer.echo(f"(abstained: {REASONS[result.reason]})")
    elif result.coverage == "partial" and result.missing:  # partial mode only
        typer.echo(f"(partial answer: the provisions do not say {result.missing})")
    typer.echo("")
    for c in result.citations:
        binding = "" if c.binding else "  [recital, not binding]"
        typer.echo(f"[{c.n}] {c.label} — {c.heading}{binding}")
    top = "n/a" if result.top_relevance is None else f"{result.top_relevance:.0%}"
    typer.echo(f"best relevance: {top}")
    typer.echo("timings ms: " + ", ".join(f"{k}={v}" for k, v in result.timings_ms.items()))
    marks = result.marks_ms
    token = marks.get("first_token_ms")
    typer.echo(
        f"first passages {marks.get('first_passages_ms', 0) / 1000:.1f} s, "
        + (f"first token {token / 1000:.1f} s" if token is not None else "no answer text")
    )
    for call in result.calls:
        tokens = f"{call.prompt_tokens} in / {call.completion_tokens} out"
        speed = f", {call.tokens_per_s} tok/s" if call.tokens_per_s else ""
        cold = {True: ", cold start", False: "", None: ""}[call.cold]
        typer.echo(f"llm {call.node}: {call.model}, {tokens}, {call.ms / 1000:.1f} s{speed}{cold}")
    for d in result.diagnostics:
        typer.echo(f"[{d.severity}] {d.message}")
    typer.echo("Informational, not legal advice.")
