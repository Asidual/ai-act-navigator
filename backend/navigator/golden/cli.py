import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import typer

from navigator.config import get_settings

app = typer.Typer(no_args_is_help=True, help="Build, review, validate and freeze the golden set.")


def _golden_path():
    return get_settings().eval_dir / "golden" / "qa.jsonl"


@app.command()
def generate(
    n: int = typer.Option(230, help="Answerable items to attempt (half en, half it)."),
    unanswerable: int = typer.Option(50, help="Unanswerable items to attempt (needs the index)."),
    approve: bool = typer.Option(
        True, "--approve/--draft", help="Approve judge-passed items, or keep them as drafts."
    ),
    writer: str = typer.Option("ollama_chat/gemma4:26b", help="LiteLLM model id of the writer."),
    judge: str = typer.Option(
        "ollama_chat/qwen3:30b-a3b-instruct-2507-q4_K_M", help="LiteLLM model id of the judge."
    ),
    seed: int = typer.Option(7),
    think: bool = typer.Option(False, help="Let thinking models reason first (slower)."),
    kinds: str = typer.Option(
        "", help="Provision kinds to ask about, comma-separated (article, annex, recital); all."
    ),
    prefix: str = typer.Option("qa", help="Id prefix of the new items (rc: golden v5, dev)."),
    out: Path = typer.Option(
        None, help="Write candidates to this file (for `apply-audit --add`), not to the set."
    ),
):
    """Generate golden items with a local writer model and a blind judge; append them.

    Provisions already used by existing items are skipped, so the command can be re-run
    (with another --seed) to top the set up. With --out the items are candidates for the
    next version: they go to that file, every reply is kept in `<out>.calls.jsonl` (rerun
    to resume), and no provision the set or the file uses, in either language, is asked
    about again. Golden v5: `--kinds recital --prefix rc --n 60 --unanswerable 0 --seed 21
    --out ../eval/golden/candidates-v5.jsonl`."""
    import time

    from navigator.corpus.build import load_provisions
    from navigator.golden.generate import (
        cached_complete,
        generate_unanswerable,
        litellm_complete,
        next_number,
        used_in_any_language,
        used_provisions,
    )
    from navigator.golden.generate import generate as run
    from navigator.golden.schema import load_golden, save_golden

    chosen = {k.strip() for k in kinds.split(",") if k.strip()} or None
    if out is not None and unanswerable > 0:
        raise typer.BadParameter("candidates are answerable only: pass --unanswerable 0")
    if out is None and prefix != "qa":  # items added to the set straight away are qa-NNNN
        raise typer.BadParameter("another id prefix is for candidates: pass --out")
    settings = get_settings()
    path = _golden_path()
    items = load_golden(path)
    candidates = load_golden(out) if out is not None and out.exists() else []
    provisions = load_provisions(settings.corpus_dir)
    started, calls = time.perf_counter(), [0]

    def complete(model: str, prompt: str) -> str:
        calls[0] += 1
        if calls[0] % 20 == 0:
            typer.echo(f"  {calls[0]} model calls, {time.perf_counter() - started:.0f} s")
        return litellm_complete(model, prompt, think=think)

    def next_id() -> int:
        return next_number([i.id for i in items + candidates], prefix)

    common = dict(approve=approve, exclude=used_provisions(items))
    if out is not None:
        common["exclude"] = used_in_any_language(items + candidates)
        complete = cached_complete(complete, out.with_suffix(".calls.jsonl"))
    try:
        new = run(
            provisions, n, complete, writer, judge, seed, start_id=next_id(), kinds=chosen,
            id_prefix=prefix, **common,
        )  # fmt: skip
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--kinds") from exc
    if out is not None:
        save_golden(out, candidates + new)
        typer.echo(f"kept {len(new)} of {n} attempts; {len(candidates) + len(new)} in {out}")
        return
    items += new
    save_golden(path, items)
    typer.echo(f"answerable: {len(new)} kept out of {n} attempts")
    if unanswerable > 0:
        from navigator.index.db import connect
        from navigator.index.embed import get_embedder
        from navigator.retrieval.search import Retriever

        with connect(settings.database_url) as conn:
            retriever = Retriever(conn, get_embedder(settings.embedder))

            def search(question: str, lang: str) -> list[str]:
                hits = retriever.search(question, lang, mode="hybrid", k=8).hits
                return [h.text for h in hits]

            common["exclude"] = used_provisions(items)
            new = generate_unanswerable(
                provisions, unanswerable, complete, search, writer, judge, seed,
                start_id=next_id(), **common,
            )  # fmt: skip
        items += new
        save_golden(path, items)
        typer.echo(f"unanswerable: {len(new)} kept out of {unanswerable} attempts")
    typer.echo(f"{len(items)} items in {path} ({time.perf_counter() - started:.0f} s)")


@app.command("generate-multihop")
def generate_multihop_cmd(
    n: int = typer.Option(90, help="Pairs to attempt (English; a third of each kind)."),
    out: Path = typer.Option(None, help="Candidates file (default eval/golden/candidates-v3)."),
    writer: str = typer.Option(
        "ollama_chat/qwen3:30b-a3b-instruct-2507-q4_K_M", help="LiteLLM model id of the writer."
    ),
    judge: str = typer.Option("ollama_chat/gemma4:26b", help="LiteLLM model id of the judge."),
    seed: int = typer.Option(11),
    kinds: str = typer.Option(
        "xref,same_article,same_section", help="Pair kinds to plan, comma-separated."
    ),
):
    """Write English multi-hop candidates (drafts, ids mh-NNNN) and append them to `out`.

    Pairs are cross-references, two paragraphs of one article, or two articles of one
    section; provisions used by the set or by earlier candidates are skipped. Candidates
    join the set only through `golden apply-audit --add`. Every model reply is kept in
    `<out>.calls.jsonl`, so an interrupted run resumes when the same command is rerun."""
    import time

    from navigator.corpus.build import load_provisions
    from navigator.corpus.sources import raw_path
    from navigator.corpus.structure import article_groups
    from navigator.golden.generate import cached_complete, litellm_complete, used_provisions
    from navigator.golden.multihop import KINDS, generate_multihop
    from navigator.golden.schema import load_golden, save_golden

    chosen = [k.strip() for k in kinds.split(",") if k.strip()]
    if not chosen or any(k not in KINDS for k in chosen):
        raise typer.BadParameter(f"kinds must be among {', '.join(KINDS)}", param_hint="--kinds")
    settings = get_settings()
    out = out or _golden_path().with_name("candidates-v3.jsonl")
    candidates = load_golden(out)
    provisions = load_provisions(settings.corpus_dir)
    groups = article_groups(raw_path(settings.corpus_dir, "aia-consolidated", "en").read_bytes())
    started, calls = time.perf_counter(), [0]

    def complete(model: str, prompt: str) -> str:
        calls[0] += 1
        if calls[0] % 20 == 0:
            typer.echo(f"  {calls[0]} model calls, {time.perf_counter() - started:.0f} s")
        try:
            return litellm_complete(model, prompt, max_tokens=1024, timeout=240)
        except Exception as exc:  # noqa: BLE001 - one failed call drops one pair
            typer.echo(f"  call {calls[0]} failed ({model}): {str(exc)[:120]}")
            raise

    start = max((int(i.id.split("-")[1]) for i in candidates), default=0) + 1
    exclude = used_provisions(load_golden(_golden_path()) + candidates)
    replies = out.with_suffix(".calls.jsonl")  # rerun the same command to resume
    cached = cached_complete(complete, replies)
    new = generate_multihop(
        provisions, groups, n, cached, writer, judge, seed, start, exclude, chosen
    )
    save_golden(out, candidates + new)
    typer.echo(f"kept {len(new)} of {n} attempts: {dict(Counter(i.pair for i in new))}")
    typer.echo(f"{len(candidates) + len(new)} candidates in {out}")


@app.command()
def translate(
    split: str = typer.Option("dev", help="Split whose approved answerable items are translated."),
    model: str = typer.Option("ollama_chat/gemma4:26b", help="LiteLLM model id of the translator."),
    out: Path = typer.Option(None, help="Candidates file (default eval/golden/candidates-v4)."),
):
    """Translate every approved answerable item of `split` into the other language (golden
    v4 candidates: drafts, ids tr-<source id>, same provisions) and append them to `out`.

    Sources already translated in `out` are skipped. Every model reply is kept in
    `<out>.calls.jsonl`, so an interrupted run resumes when the same command is rerun.
    Candidates join the set only through `golden apply-audit --add`."""
    from navigator.corpus.build import load_provisions
    from navigator.golden.generate import _json_object, cached_complete, litellm_complete
    from navigator.golden.schema import load_golden, save_golden
    from navigator.golden.translate import translate_items, translation_sources

    settings = get_settings()
    out = out or _golden_path().with_name("candidates-v4.jsonl")
    candidates = load_golden(out)
    done = {c.translation_of for c in candidates}
    sources = [
        s for s in translation_sources(load_golden(_golden_path()), split) if s.id not in done
    ]

    def complete(model_id: str, prompt: str) -> str:
        return litellm_complete(model_id, prompt, max_tokens=1024, timeout=240, temperature=0.0)

    # a reply with no JSON object is recorded but asked again on the next run
    cached = cached_complete(
        complete, out.with_suffix(".calls.jsonl"), keep=lambda reply: bool(_json_object(reply))
    )
    typer.echo(f"{len(sources)} items to translate ({len(done)} already in {out})")
    new, failed = translate_items(sources, load_provisions(settings.corpus_dir), cached, model)
    save_golden(out, candidates + new)
    typer.echo(
        f"kept {len(new)}, failed {len(failed)}" + (f": {', '.join(failed)}" if failed else "")
    )
    typer.echo(f"{len(candidates) + len(new)} candidates in {out}")


@app.command()
def review():
    """Review drafts one by one: a approve, c contested, r reject, e edit, s skip, q quit."""
    from navigator.corpus.build import load_provisions
    from navigator.golden.review import apply_review
    from navigator.golden.schema import load_golden, save_golden

    path = _golden_path()
    items = load_golden(path)
    texts = {(p.lang, p.id): p.text for p in load_provisions(get_settings().corpus_dir)}
    drafts = [i for i, item in enumerate(items) if item.status == "draft"]
    typer.echo(f"{len(drafts)} drafts to review")
    for index in drafts:
        item = items[index]
        typer.echo("\n" + "=" * 78)
        typer.echo(f"{item.id} [{item.lang}] {item.type}\nQ: {item.question}")
        for pid in item.expected_provisions:
            typer.echo(f"\n--- {pid}\n{texts.get((item.lang, pid), '(missing)')[:1500]}")
        key = typer.prompt("\n[a/c/r/e/s/q]", default="s").strip().lower()
        if key == "q":
            break
        question = typer.prompt("New question") if key == "e" else None
        items[index] = apply_review(item, key, question=question)
        save_golden(path, items)  # after every decision, so nothing is lost


@app.command()
def validate():
    """Check ids, splits and expected provisions against the corpus."""
    from navigator.corpus.build import load_provisions
    from navigator.golden.schema import load_golden, validate_golden

    items = load_golden(_golden_path())
    ids = {p.id for p in load_provisions(get_settings().corpus_dir)}
    errors = validate_golden(items, ids)
    for e in errors:
        typer.echo(e)
    counts = Counter((i.lang, i.type, i.status) for i in items)
    for key, value in sorted(counts.items()):
        typer.echo(f"  {' '.join(key):35} {value}")
    raise typer.Exit(1 if errors else 0)


@app.command("apply-audit")
def apply_audit_cmd(
    audit: Path = typer.Option(..., help="One audit decision per item (JSONL)."),
    archive: str = typer.Option("v1", help="Folder, next to the set, that keeps the old one."),
    add: Path = typer.Option(
        None, help="Candidates the audit decides on; they are appended, the set is kept."
    ),
    version: str = typer.Option(
        None, help="Audit version in the notes (default v2, v3 with --add; v4: pass it)."
    ),
):
    """Build the next version of the set from an audit; the old set and its FROZEN.json are
    kept in eval/golden/<archive>/. Without --add the audit decides every item of the set
    (v1 -> v2); with --add it decides the candidates, which are appended (v2 -> v3 with the
    multi-hop candidates; v3 -> v4 with `--add candidates-v4.jsonl --archive v3 --version
    v4`, the translations; v4 -> v5 with `--add candidates-v5.jsonl --archive v4 --version
    v5`, the recital items, where a decision on an item already in the set fixes it). Run
    `golden validate` and `golden freeze` after it."""
    import shutil

    from navigator.golden.audit import add_audited, apply_audit, load_audit
    from navigator.golden.schema import load_golden, save_golden

    path = _golden_path()
    decisions = load_audit(audit)
    if add is not None:  # checked before anything is archived or written
        items = add_audited(load_golden(path), load_golden(add), decisions, version or "v3")
    else:
        items = apply_audit(load_golden(path), decisions, version or "v2")
    old = path.parent / archive
    if old.exists():
        raise typer.BadParameter(f"{old} exists: the old set is archived already")
    old.mkdir()
    for name in (path.name, "FROZEN.json"):
        if (path.parent / name).exists():
            shutil.copy2(path.parent / name, old / name)
    save_golden(path, items)
    typer.echo(f"{len(items)} items written to {path}; the old set is in {old}")


@app.command()
def freeze(
    version: int = typer.Option(1, help="Version of the set, recorded in FROZEN.json."),
    audit: str = typer.Option(None, help="The audit the set was built from (repo path)."),
):
    """Mark the CI fast subset, then record the set's sha256 and counts in FROZEN.json."""
    from navigator.golden.schema import (
        AUTO_NOTE,
        golden_sha256,
        load_golden,
        mark_fast,
        save_golden,
    )

    path = _golden_path()
    items = mark_fast(load_golden(path))
    save_golden(path, items)
    approved = [i for i in items if i.status == "approved"]
    summary = {
        "file": "eval/golden/qa.jsonl",
        "version": version,
        "sha256": golden_sha256(path),
        "frozen_on": datetime.now(UTC).date().isoformat(),
        "items": len(items),
        "by_status": dict(Counter(i.status for i in items)),
        "by_lang_type": dict(
            Counter(f"{i.lang}/{i.type}" for i in items if i.status == "approved")
        ),
        "by_split": dict(Counter(i.split for i in items if i.status == "approved")),
        "fast": sum(i.fast for i in items),
        "by_origin": dict(Counter(i.origin for i in approved)),
        "human_reviewed": not any(AUTO_NOTE in i.notes for i in approved),
    }
    if audit:
        summary["audit"] = audit
        summary["audited_by"] = "Claude agents (Sonnet, Opus on doubtful items); not a person"
    out = path.with_name("FROZEN.json")
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(json.dumps(summary, indent=2))
