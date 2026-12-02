import json
from pathlib import Path

import typer

from navigator.config import get_settings

app = typer.Typer(
    no_args_is_help=True, help="Measure retrieval on the golden set; gate regressions."
)


def _sha256(path: Path) -> str:
    from navigator.golden.schema import golden_sha256

    return golden_sha256(path) if path.exists() else "missing"


@app.command()
def retrieval(
    embedder: str = typer.Option(None, help="Embedder key (default from settings)."),
    reranker: str = typer.Option(None, help="Reranker key or 'none' (default from settings)."),
    mode: str = typer.Option("hybrid_rerank", help="dense, lexical, hybrid, hybrid_rerank."),
    split: str = typer.Option("dev", help="dev (tuning) or test (reported numbers)."),
    fast: bool = typer.Option(False, "--fast", help="Only the CI subset (fast = true)."),
    candidates: int = typer.Option(50, help="Candidates per retriever before fusion/rerank."),
    contextual: bool = typer.Option(
        False, "--contextual", help="Search the '<embedder>+ctx' index (contextual chunks)."
    ),
    out: Path = typer.Option(None, help="Run file (default eval/results/<split>-...json)."),
):
    """Run the approved golden items of one split through the retriever and save the run."""
    from navigator.eval.retrieval import run_retrieval_eval, select_items
    from navigator.golden.schema import load_golden
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.rerank import get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    embedder = embedder or settings.embedder
    reranker = (reranker or settings.reranker) if mode == "hybrid_rerank" else "none"
    golden_path = settings.eval_dir / "golden" / "qa.jsonl"
    golden_sha = _sha256(golden_path)
    frozen_path = golden_path.with_name("FROZEN.json")
    frozen = frozen_path.exists() and json.loads(frozen_path.read_text())["sha256"] == golden_sha
    if not frozen:
        typer.echo("warning: the golden set is not frozen (or changed since); run is not final")
    items = select_items(load_golden(golden_path), split, fast)
    meta = {
        "split": split,
        "fast": fast,
        "embedder": embedder,
        "reranker": reranker,
        "golden_sha256": golden_sha,
        "golden_frozen": frozen,
        "manifest_sha256": _sha256(settings.corpus_dir / "manifest.json"),
        "index_model": f"{embedder}+ctx" if contextual else embedder,
    }
    from navigator.corpus.build import load_chunks
    from navigator.eval.metrics import partial_chunk_ids

    partial = partial_chunk_ids(load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl"))
    with connect(settings.database_url) as conn:
        retriever = Retriever(
            conn, get_embedder(embedder), get_reranker(reranker), index_model=meta["index_model"]
        )
        run = run_retrieval_eval(
            items, retriever, mode, candidates=candidates, meta=meta, partial=partial
        )
    if out is None:
        ctx = "+ctx" if contextual else ""
        name = f"{split}{'-fast' if fast else ''}-{embedder}{ctx}-{mode}-c{candidates}.json"
        out = settings.eval_dir / "results" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(json.dumps({"metrics": run.metrics, "latency_ms": run.latency_ms}, indent=2))
    typer.echo(f"-> {out}")


@app.command()
def report():
    """Regenerate eval/results/README.md from the run files."""
    from navigator.eval.report import write_report

    typer.echo(f"-> {write_report(get_settings().eval_dir / 'results')}")


@app.command()
def gate(
    run: Path = typer.Option(..., help="Run file to check."),
    baseline: Path = typer.Option(..., help="Committed baseline run file."),
    tolerance: float = typer.Option(0.02, help="Allowed drop of recall@5 and MRR."),
):
    """Exit 1 if recall@5 or MRR fell below the baseline, or the inputs changed."""
    from navigator.eval.gate import check_gate
    from navigator.eval.retrieval import EvalRun

    if not baseline.exists():
        typer.echo(f"no baseline at {baseline}")
        raise typer.Exit(1)
    new = EvalRun.model_validate_json(run.read_text(encoding="utf-8"))
    old = EvalRun.model_validate_json(baseline.read_text(encoding="utf-8"))
    failures = check_gate(new, old, tolerance)
    for f in failures:
        typer.echo(f"FAIL {f}")
    if not failures:
        typer.echo(
            "PASS " + ", ".join(f"{m}={new.metrics.get(m)} (baseline {old.metrics.get(m)})"
                                for m in ("recall@5", "mrr"))
        )  # fmt: skip
    raise typer.Exit(1 if failures else 0)
