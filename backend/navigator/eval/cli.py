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
    lang: str = typer.Option(None, help="Only items in this language (en, it)."),
    expand_top: int = typer.Option(
        None, help="Follow the cross-references of the top N hits (hybrid_rerank only)."
    ),
    expand_max: int = typer.Option(20, help="Chunks added by the expansion, at most."),
    expand_placement: str = typer.Option(
        "rerank", help="rerank: score added chunks; pin: put each after the hit citing it."
    ),
    parent: bool = typer.Option(
        False, "--parent", help="Merge hits of one short article into the article."
    ),
    stages: bool = typer.Option(
        False, "--stages", help="Record each expected provision's rank in every search stage."
    ),
    as_answered: bool = typer.Option(
        False,
        "--as-answered",
        help="Search as the answer path does (settings: expansion per language, "
        "answer_passages, search_max_recitals) and report recall@shown.",
    ),  # fmt: skip
    out: Path = typer.Option(None, help="Run file (default eval/results/<split>-...json)."),
):
    """Run the approved golden items of one split through the retriever and save the run."""
    from navigator.eval.retrieval import run_retrieval_eval, select_items
    from navigator.golden.schema import load_golden
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.expand import Expand
    from navigator.retrieval.rerank import get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    if as_answered and (expand_top is not None or parent or mode != "hybrid_rerank"):
        raise typer.BadParameter(
            "--as-answered takes the search options from the settings, in hybrid_rerank: "
            "leave out --expand-top, --parent and --mode",
            param_hint="--as-answered",
        )
    expand = None
    if expand_top is not None:
        expand = Expand(top=expand_top, max_added=expand_max, placement=expand_placement)
    embedder = embedder or settings.embedder
    reranker = (reranker or settings.reranker) if mode == "hybrid_rerank" else "none"
    golden_path = settings.eval_dir / "golden" / "qa.jsonl"
    golden_sha = _sha256(golden_path)
    frozen_path = golden_path.with_name("FROZEN.json")
    frozen = frozen_path.exists() and json.loads(frozen_path.read_text())["sha256"] == golden_sha
    if not frozen:
        typer.echo("warning: the golden set is not frozen (or changed since); run is not final")
    items = select_items(load_golden(golden_path), split, fast, lang)
    meta = {
        "split": split,
        "fast": fast,
        "lang": lang,
        "embedder": embedder,
        "reranker": reranker,
        "golden_sha256": golden_sha,
        "golden_frozen": frozen,
        "manifest_sha256": _sha256(settings.corpus_dir / "manifest.json"),
        "index_model": f"{embedder}+ctx" if contextual else embedder,
    }
    if as_answered:
        meta |= {
            "as_answered": True,
            "search_expand": settings.search_expand,
            "search_expand_langs": settings.search_expand_langs,
            "search_parent": settings.search_parent,
            "passages": settings.answer_passages,
            "search_max_recitals": settings.search_max_recitals,
        }
    from navigator.corpus.build import load_chunks
    from navigator.eval.metrics import partial_chunk_ids

    partial = partial_chunk_ids(load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl"))
    articles = None
    if parent or (as_answered and settings.search_parent):
        from navigator.corpus.build import load_provisions
        from navigator.retrieval.parent import article_texts

        articles = article_texts(load_provisions(settings.corpus_dir))
    with connect(settings.database_url) as conn:
        retriever = Retriever(
            conn, get_embedder(embedder), get_reranker(reranker),
            index_model=meta["index_model"], articles=articles,
        )  # fmt: skip
        run = run_retrieval_eval(
            items, retriever, mode, candidates=candidates, meta=meta, partial=partial,
            expand=expand, parent=parent, stages=stages,
            options_for=settings.search_options if as_answered else None,
            shown_k=settings.answer_passages if as_answered else None,
        )  # fmt: skip
    if out is None:
        ctx = "+ctx" if contextual else ""
        answered = ""
        if as_answered:
            cap = settings.search_max_recitals
            answered = f"-answered-k{settings.answer_passages}" + (
                f"-rcap{cap}" if cap is not None else ""
            )
        name = (
            f"{split}{'-fast' if fast else ''}{'-' + lang if lang else ''}-{embedder}{ctx}"
            f"-{mode}-c{candidates}{'-' + expand.label if expand else ''}"
            f"{'-parent' if parent else ''}{answered}{'-stages' if stages else ''}.json"
        )
        out = settings.eval_dir / "results" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(json.dumps({"metrics": run.metrics, "latency_ms": run.latency_ms}, indent=2))
    typer.echo(f"-> {out}")


@app.command()
def answers(
    split: str = typer.Option("dev", help="dev (tuning) or test (reported numbers)."),
    candidates: int = typer.Option(50, help="Candidates per retriever before rerank."),
    limit: int = typer.Option(0, help="Only the first N items (0 = all), for a quick check."),
    grade: str = typer.Option(
        None, help="Source check: off, filter or partial (default from settings)."
    ),
    originals: bool = typer.Option(
        False, "--originals", help="Leave out the translated pairs (golden v4): the 86 dev items."
    ),
    out: Path = typer.Option(None, help="Run file (default eval/results/answers/<split>-...)."),
):
    """Answer the golden questions of one split (relevance gate off) and save the run with a
    threshold sweep, so the gate is tuned offline."""
    from navigator.answer.grade import grading_options
    from navigator.answer.graph import build_answer_graph
    from navigator.answer.llm import ollama_stream
    from navigator.corpus.build import load_chunks
    from navigator.eval.answers import run_answer_eval, select_answer_items
    from navigator.eval.metrics import partial_chunk_ids
    from navigator.golden.schema import load_golden
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.expand import parse_expand
    from navigator.retrieval.parent import articles_if_needed
    from navigator.retrieval.rerank import get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    mode = settings.answer_grade if grade is None else grade
    if mode not in ("off", "filter", "partial"):
        raise typer.BadParameter("--grade is off, filter or partial")
    golden_path = settings.eval_dir / "golden" / "qa.jsonl"
    items = select_answer_items(load_golden(golden_path), split, limit, originals)
    meta = {
        "split": split,
        "limit": limit,
        "originals": originals,
        "model": settings.answer_model,
        "embedder": settings.embedder,
        "reranker": settings.reranker,
        "candidates": candidates,
        "grade": mode,
        "search_expand": settings.search_expand,
        "search_expand_langs": settings.search_expand_langs,
        "search_parent": settings.search_parent,
        "passages": settings.answer_passages,
        "search_max_recitals": settings.search_max_recitals,
        "golden_sha256": _sha256(golden_path),
        "manifest_sha256": _sha256(settings.corpus_dir / "manifest.json"),
    }

    def progress(n: int, total: int, item) -> None:
        top = "n/a" if item.top_relevance is None else f"{item.top_relevance:.2f}"
        typer.echo(f"{n}/{total} {item.id} {item.type} -> {item.reason} (top {top})")

    if out is None:
        model = settings.answer_model.split("/")[-1].replace(":", "-")
        tag = {"off": "", "filter": "-filter", "partial": "-grade"}[mode]
        expand = parse_expand(settings.search_expand)
        tag += ("-" + expand.label if expand else "") + (
            "-parent" if settings.search_parent else ""
        )
        if settings.answer_passages != 8:
            tag += f"-k{settings.answer_passages}"
        if settings.search_max_recitals is not None:
            tag += f"-rcap{settings.search_max_recitals}"
        suffix = tag + ("-orig" if originals else "") + (f"-n{limit}" if limit else "")
        out = (
            settings.eval_dir
            / "results"
            / "answers"
            / f"{split}-{model}-c{candidates}{suffix}.json"
        )
    # an interrupted run resumes from here (same setup and commit); git-ignored
    checkpoint = out.with_name(out.stem + ".partial.jsonl")
    if checkpoint.exists():
        typer.echo(f"Resuming from {checkpoint}")
    with connect(settings.database_url) as conn:
        retriever = Retriever(
            conn, get_embedder(settings.embedder), get_reranker(settings.reranker),
            articles=articles_if_needed(settings),
        )  # fmt: skip
        graph = build_answer_graph(
            retriever, ollama_stream(settings.answer_model), threshold=0.0,
            k=settings.answer_passages, candidates=candidates,
            search_options=settings.search_options,
            **grading_options(mode, settings.answer_model),
        )  # fmt: skip
        partial = partial_chunk_ids(load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl"))
        run = run_answer_eval(
            items, graph, meta, progress=progress, checkpoint=checkpoint, partial=partial
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    checkpoint.unlink(missing_ok=True)
    for row in run.sweep:
        typer.echo(json.dumps(row))
    typer.echo(f"-> {out}")


@app.command("rerank-bench")
def rerank_bench(
    split: str = typer.Option("dev", help="Golden split whose answerable items are scored."),
    variants: str = typer.Option(
        None, help="Comma-separated reranker keys (default: all; the reference runs first)."
    ),
    limit: int = typer.Option(0, help="Only the first N items (0 = all), for a smoke check."),
    out_dir: Path = typer.Option(None, help="Default eval/results/rerank-bench/."),
):
    """Score the same fused candidates with every reranker key, interleaved per question:
    speed, memory and agreement with fp32 (phase D)."""
    from navigator.eval.rerank_bench import REFERENCE, run_bench
    from navigator.eval.retrieval import git_sha, select_items
    from navigator.golden.schema import load_golden
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.rerank import RERANKERS, get_reranker
    from navigator.retrieval.search import Retriever

    settings = get_settings()
    keys = variants.split(",") if variants else list(RERANKERS)
    keys = [REFERENCE] + [k for k in keys if k != REFERENCE]
    unknown = [k for k in keys if k not in RERANKERS]
    if unknown:
        raise typer.BadParameter(f"unknown reranker keys: {unknown}")
    golden_path = settings.eval_dir / "golden" / "qa.jsonl"
    items = [i for i in select_items(load_golden(golden_path), split, False)
             if i.type != "unanswerable"]  # fmt: skip
    if limit:
        items = items[:limit]
    meta = {
        "golden_sha256": _sha256(golden_path),
        "git_sha": git_sha(),
        "embedder": settings.embedder,
        "limit": limit,
    }
    out_dir = out_dir or settings.eval_dir / "results" / "rerank-bench"
    with connect(settings.database_url) as conn:
        retriever = Retriever(conn, get_embedder(settings.embedder))
        summaries = run_bench(
            retriever, items, keys, lambda key: get_reranker(key, settings.models_dir),
            out_dir, split, meta, echo=typer.echo,
        )  # fmt: skip
    for row in summaries.values():
        typer.echo(json.dumps(row))
    typer.echo(f"-> {out_dir}")


@app.command("tune-gate")
def tune_gate(
    run: Path = typer.Option(..., help="Answer run file (from `eval answers`) to tune on."),
):
    """Choose the relevance gate from the run's sweep (best balanced abstention, ties to the
    lower threshold) and report the run at it. Tune on dev only."""
    from navigator.eval.answers import (
        THRESHOLDS,
        AnswerRun,
        apply_threshold,
        best_threshold,
        sweep,
    )

    loaded = AnswerRun.model_validate_json(run.read_text(encoding="utf-8"))
    if loaded.meta.get("split") != "dev":
        typer.echo("refusing: the gate is tuned on dev only")
        raise typer.Exit(1)
    if loaded.meta.get("limit"):
        typer.echo("refusing: a --limit run is a smoke check, not a sample to tune on")
        raise typer.Exit(1)
    # Recompute from the per-item results, so the sweep follows the current metric code.
    loaded = loaded.model_copy(update={"sweep": sweep(loaded.items, THRESHOLDS)})
    chosen = best_threshold(loaded.sweep)
    tuned = apply_threshold(loaded, chosen)
    run.write_text(tuned.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(json.dumps(tuned.metrics))
    typer.echo(f"gate threshold: {chosen} (set ANSWER_THRESHOLD or the default in config.py)")


@app.command()
def rescore(
    archive: str = typer.Option(
        "golden-v1", help="Folder in eval/results that keeps the runs as first scored."
    ),
    file: Path = typer.Option(
        None, help="Rescore only this retrieval run file, in place (e.g. the CI baseline)."
    ),
):
    """Score every stored run against the current golden set, without calling any model:
    retrieval runs keep their hits, answer runs their answers. Runs scored on another
    version of the set are first copied, unchanged, to eval/results/<archive>/. With
    --file, only that retrieval run is rescored, in place (git keeps the old one)."""
    import shutil

    from navigator.eval.answers import AnswerRun
    from navigator.eval.answers import rescore as rescore_answers
    from navigator.eval.retrieval import EvalRun, rescore_file
    from navigator.eval.retrieval import rescore as rescore_retrieval
    from navigator.golden.schema import load_golden

    settings = get_settings()
    golden_path = settings.eval_dir / "golden" / "qa.jsonl"
    golden, sha = load_golden(golden_path), _sha256(golden_path)
    if file is not None:
        new = rescore_file(file, golden, sha)
        typer.echo(f"{file}: {json.dumps(new.metrics)}")
        return
    results = settings.eval_dir / "results"
    kinds = [
        (results, EvalRun, rescore_retrieval),
        (results / "answers", AnswerRun, rescore_answers),
    ]
    for folder, model, fn in kinds:
        for path in sorted(folder.glob("*.json")):
            run = model.model_validate_json(path.read_text(encoding="utf-8"))
            if run.meta.get("golden_sha256") == sha:
                continue
            keep = results / archive / path.relative_to(results)
            keep.parent.mkdir(parents=True, exist_ok=True)
            if not keep.exists():
                shutil.copy2(path, keep)
            new = fn(run, golden, sha)
            path.write_text(new.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
            typer.echo(f"{path.relative_to(results)}: {json.dumps(new.metrics)}")


@app.command()
def compare(
    a: Path = typer.Option(..., help="Baseline retrieval run."),
    b: Path = typer.Option(..., help="Run compared with it, on the items both scored."),
    key: str = typer.Option("recall@5"),
    type: str = typer.Option(None, help="Only items of this type (e.g. multi_hop)."),
    pair: str = typer.Option(None, help="Only multi-hop items of this pair kind (or v1)."),
    lang: str = typer.Option(None, help="Only items in this language (en, it)."),
    by_question: bool = typer.Option(
        False,
        "--by-question",
        help="Resample questions, not items: a translation goes with its source.",
    ),  # fmt: skip
):
    """Paired change of one metric between two retrieval runs, with its 95 % interval."""
    from navigator.eval.retrieval import EvalRun, paired_change, question_groups
    from navigator.golden.schema import load_golden

    runs = [EvalRun.model_validate_json(p.read_text(encoding="utf-8")) for p in (a, b)]
    groups = None
    if by_question:
        groups = question_groups(load_golden(get_settings().eval_dir / "golden" / "qa.jsonl"))
    typer.echo(
        json.dumps(paired_change(*runs, key=key, type=type, pair=pair, lang=lang, groups=groups))
    )


@app.command("lang-pairs")
def lang_pairs_cmd(
    run: Path = typer.Option(..., help="A retrieval run made with --stages."),
    out: Path = typer.Option(None, help="Report file (default eval/results/lang-pairs/<run>)."),
    within: int = typer.Option(
        None, help="Candidate window of the dense, lexical, fused stages (default: the run's)."
    ),
):
    """English against Italian on the translated pairs of the golden set, stage by stage,
    with the Italian - English difference and its paired 95 % interval."""
    from navigator.eval.langpairs import pair_report
    from navigator.eval.retrieval import EvalRun
    from navigator.golden.schema import load_golden

    settings = get_settings()
    traced = EvalRun.model_validate_json(run.read_text(encoding="utf-8"))
    golden = load_golden(settings.eval_dir / "golden" / "qa.jsonl")
    try:
        golden_sha = _sha256(settings.eval_dir / "golden" / "qa.jsonl")
        result = pair_report(traced, golden, within, golden_sha)
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--run") from exc
    result = {"run": run.name, "run_meta": traced.meta, **result}
    out = out or settings.eval_dir / "results" / "lang-pairs" / run.name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(f"{result['n_pairs']} pairs, {len(result['skipped'])} skipped")
    for name, group in result["groups"].items():
        typer.echo(f"\n{name} (n={group['n']})")
        for metric, v in group.items():
            if isinstance(v, dict) and "diff" in v:
                lo, hi = v["ci"]
                typer.echo(
                    f"  {metric:12} en {v['en']:.3f}  it {v['it']:.3f}  "
                    f"diff {v['diff']:+.3f}  [{lo:+.3f}, {hi:+.3f}]"
                )
    t = result["translation"]
    typer.echo(f"\ntranslated against original (n={t['n']})")
    for metric in ("recall@5", "mrr"):
        if metric in t:
            v, (lo, hi) = t[metric], t[metric]["ci"]
            typer.echo(
                f"  {metric:12} original {v['original']:.3f}  translated {v['translated']:.3f}  "
                f"diff {v['diff']:+.3f}  [{lo:+.3f}, {hi:+.3f}]"
            )
    typer.echo(f"\n{len(result['losses'])} pairs where Italian finds less -> {out}")


@app.command("ts-check")
def ts_check_cmd(
    run: Path = typer.Option(..., help="A retrieval run made with --stages."),
    out: Path = typer.Option(None, help="Report (default eval/results/lang-pairs/ts-check-<run>)."),
):
    """The Italian lexical misses of the translated pairs, token by token: query lexemes the
    expected provision's chunks lack, and the chunks' full lexical rank (needs the index)."""
    from navigator.eval.retrieval import EvalRun
    from navigator.eval.tscheck import ts_check
    from navigator.golden.schema import load_golden
    from navigator.index.db import connect

    settings = get_settings()
    traced = EvalRun.model_validate_json(run.read_text(encoding="utf-8"))
    golden = load_golden(settings.eval_dir / "golden" / "qa.jsonl")
    with connect(settings.database_url) as conn:
        try:
            cases = ts_check(conn, traced, golden)
        except ValueError as exc:
            raise typer.BadParameter(str(exc), param_hint="--run") from exc
    out = out or settings.eval_dir / "results" / "lang-pairs" / f"ts-check-{run.name}"
    out.parent.mkdir(parents=True, exist_ok=True)
    result = {"run": run.name, "golden_sha256": traced.meta.get("golden_sha256"), "cases": cases}
    out.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    for c in cases:
        it = c["it"]
        typer.echo(
            f"{c['it_id']:14} {c['provision']:28} en lexical {c['en']['candidate_rank']:>3}  "
            f"it full rank {it['full_rank'] if it['full_rank'] is not None else '-':>5}  "
            f"it missing {', '.join(it['missing']) or '-'}"
        )
    typer.echo(f"{len(cases)} Italian lexical misses -> {out}")


@app.command("lang-gate")
def lang_gate_cmd(
    a: Path = typer.Option(..., help="Baseline retrieval run."),
    b: Path = typer.Option(..., help="Candidate run, on the same split."),
    rule: str = typer.Option("dev", help="dev: the gate for a test run; adoption: the test rule."),
    lang: str = typer.Option("it", help="Language the adoption rule judges (adoption only)."),
):
    """The Italian work's `dev` gate or `test` adoption rule, fixed before the runs (design
    2026-12-20): prints the numbers and the verdict."""
    from navigator.eval.langpairs import adoption_rule, dev_gate
    from navigator.eval.retrieval import EvalRun
    from navigator.golden.schema import load_golden

    base, new = (EvalRun.model_validate_json(p.read_text(encoding="utf-8")) for p in (a, b))
    try:
        if rule == "dev":
            golden = load_golden(get_settings().eval_dir / "golden" / "qa.jsonl")
            typer.echo(json.dumps(dev_gate(base, new, golden)))
        elif rule == "adoption":
            typer.echo(json.dumps(adoption_rule(base, new, lang)))
        else:
            raise typer.BadParameter("rule must be dev or adoption", param_hint="--rule")
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--b") from exc


@app.command("context-gate")
def context_gate_cmd(
    a: list[Path] = typer.Option(..., help="Baseline run(s): one retrieval run, or answer runs."),
    b: list[Path] = typer.Option(..., help="Candidate run(s), on the same items."),
    rule: str = typer.Option(
        "retrieval",
        help="retrieval: recall@shown (runs --as-answered); recitals: the same plus the "
        "recital questions of golden v5; answers: 3 runs a side; test: the confirmation on "
        "`test`, a retrieval run then an answer run a side.",
    ),
):
    """The answer-context gate, fixed before the runs (design 2026-12-21): prints the
    numbers and the verdict."""
    from navigator.eval.answers import AnswerRun
    from navigator.eval.context_gate import answer_rule, recital_rule, retrieval_rule, test_rule
    from navigator.eval.retrieval import EvalRun
    from navigator.golden.schema import load_golden

    try:
        if rule in ("retrieval", "recitals"):
            if len(a) != 1 or len(b) != 1:
                raise typer.BadParameter(f"the {rule} rule takes one run a side")
            base, new = (EvalRun.model_validate_json(p.read_text(encoding="utf-8"))
                         for p in (a[0], b[0]))  # fmt: skip
            golden = load_golden(get_settings().eval_dir / "golden" / "qa.jsonl")
            judge = retrieval_rule if rule == "retrieval" else recital_rule
            verdict = judge(base, new, golden)
        elif rule == "answers":
            load = [AnswerRun.model_validate_json(p.read_text(encoding="utf-8")) for p in a + b]
            verdict = answer_rule(load[: len(a)], load[len(a) :])
        elif rule == "test":
            if len(a) != 2 or len(b) != 2:
                raise typer.BadParameter("the test rule takes a retrieval and an answer run a side")
            searches = [EvalRun.model_validate_json(p.read_text(encoding="utf-8"))
                        for p in (a[0], b[0])]  # fmt: skip
            answers = [AnswerRun.model_validate_json(p.read_text(encoding="utf-8"))
                       for p in (a[1], b[1])]  # fmt: skip
            golden = load_golden(get_settings().eval_dir / "golden" / "qa.jsonl")
            verdict = test_rule((searches[0], searches[1]), *answers, golden)
        else:
            raise typer.BadParameter(
                "rule must be retrieval, recitals, answers or test", param_hint="--rule"
            )
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--b") from exc
    typer.echo(json.dumps(verdict))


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


@app.command("review-sheet")
def review_sheet(
    run: Path = typer.Option(..., help="Answer run file (from `eval answers`)."),
    out: Path = typer.Option(..., help="New sheet to write, e.g. ../eval/review/x.md."),
    controls: int = typer.Option(20, help="Ordinary answers mixed in as controls."),
):
    """Write a review sheet: answers that cite none of the expected provisions, answered
    unanswerable questions and a seeded sample of controls, in random order."""
    from navigator.corpus.build import load_chunks
    from navigator.eval.answers import AnswerRun
    from navigator.eval.review import provision_texts, select_for_review, write_sheet

    settings = get_settings()
    answer_run = AnswerRun.model_validate_json(run.read_text(encoding="utf-8"))
    chunks = load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl")
    chosen = select_for_review(answer_run.items, controls=controls)
    golden = answer_run.meta.get("golden_sha256")
    write_sheet(chosen, provision_texts(chunks), out, name=run.stem, golden_sha=golden)
    typer.echo(f"{len(chosen)} answers -> {out}")


@app.command()
def judge(
    run: Path = typer.Option(..., help="Answer run file (from `eval answers`)."),
    only_reviewed: Path = typer.Option(
        None, help="Judge only the items of this review sheet, and report agreement with it."
    ),
    rubric: str = typer.Option("v1", help="Judge prompts: v1, v2 or v3 (see eval/judge.py)."),
):
    """Judge the answers of a run with a local model: answer right, sentences supported.
    Resumable; -> eval/results/judge/<run>[.reviewed].json"""
    from navigator.answer.grade import ollama_complete
    from navigator.corpus.build import load_chunks
    from navigator.eval.answers import AnswerRun
    from navigator.eval.judge import JUDGE_CTX, judge_agreement, run_judge
    from navigator.eval.review import parse_sheet, provision_texts
    from navigator.golden.schema import load_golden

    settings = get_settings()
    answer_run = AnswerRun.model_validate_json(run.read_text(encoding="utf-8"))
    items, labels = answer_run.items, None
    if only_reviewed:
        labels = parse_sheet(only_reviewed.read_text(encoding="utf-8"))
        items = [i for i in items if i.id in labels]
    golden = load_golden(settings.eval_dir / "golden" / "qa.jsonl")
    references = {g.id: g.reference_answer for g in golden}
    chunks = load_chunks(settings.corpus_dir / "processed" / "chunks.jsonl")
    out = settings.eval_dir / "results" / "judge" / (
        run.stem + (".reviewed" if only_reviewed else "")
        + ("" if rubric == "v1" else f".{rubric}") + ".json"
    )  # fmt: skip
    checkpoint = out.with_name(out.stem + ".partial.jsonl")
    if checkpoint.exists():
        typer.echo(f"Resuming from {checkpoint}")
    meta = {"run": run.stem, "model": settings.judge_model, "only_reviewed": bool(only_reviewed),
            "golden_sha256": _sha256(settings.eval_dir / "golden" / "qa.jsonl")}  # fmt: skip

    def progress(n: int, total: int, item) -> None:
        typer.echo(f"{n}/{total} {item.id} answer={item.answer} supported={item.supported}")

    complete = ollama_complete(settings.judge_model, JUDGE_CTX)
    result = run_judge(
        items, references, provision_texts(chunks), complete, meta,
        checkpoint=checkpoint, progress=progress, rubric=rubric,
    )  # fmt: skip
    out.write_text(result.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    checkpoint.unlink(missing_ok=True)
    typer.echo(json.dumps(result.metrics))
    if labels:
        typer.echo(json.dumps(judge_agreement(result.items, labels)))
    typer.echo(f"-> {out}")


@app.command("review-status")
def review_status(sheet: Path = typer.Option(..., help="A review sheet being filled in.")):
    """How many items of a review sheet are done, and the labels so far."""
    from collections import Counter

    from navigator.eval.review import parse_sheet

    labels = parse_sheet(sheet.read_text(encoding="utf-8"))
    done = [v for v in labels.values() if v]
    typer.echo(f"{len(done)} of {len(labels)} reviewed")
    for key in ("answer", "supported", "golden"):
        typer.echo(f"{key}: {dict(Counter(v[key] for v in done))}")
