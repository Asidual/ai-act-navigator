import json
from collections import Counter
from datetime import UTC, datetime

import typer

from navigator.config import get_settings

app = typer.Typer(no_args_is_help=True, help="Build, review, validate and freeze the golden set.")


def _golden_path():
    return get_settings().eval_dir / "golden" / "qa.jsonl"


@app.command()
def generate(
    n: int = typer.Option(160, help="Number of drafts to attempt (half en, half it)."),
    writer: str = typer.Option("ollama_chat/gemma4:26b", help="LiteLLM model id of the writer."),
    judge: str = typer.Option("ollama_chat/qwen3:30b", help="LiteLLM model id of the judge."),
    seed: int = typer.Option(7),
    think: bool = typer.Option(False, help="Let thinking models reason first (slower)."),
):
    """Generate draft items with a local writer model and a blind judge; append them."""
    from functools import partial

    from navigator.corpus.build import load_provisions
    from navigator.golden.generate import generate as run
    from navigator.golden.generate import litellm_complete
    from navigator.golden.schema import load_golden, save_golden

    path = _golden_path()
    existing = load_golden(path)
    start = max((int(i.id.split("-")[1]) for i in existing), default=0) + 1
    provisions = load_provisions(get_settings().corpus_dir)
    complete = partial(litellm_complete, think=think)
    new = run(provisions, n, complete, writer, judge, seed, start_id=start)
    save_golden(path, existing + new)
    typer.echo(f"{len(new)} drafts kept out of {n} attempts -> {path}")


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


@app.command()
def freeze():
    """Record the golden set's sha256 and counts in eval/golden/FROZEN.json."""
    from navigator.golden.schema import golden_sha256, load_golden

    path = _golden_path()
    items = load_golden(path)
    summary = {
        "file": "eval/golden/qa.jsonl",
        "sha256": golden_sha256(path),
        "frozen_on": datetime.now(UTC).date().isoformat(),
        "items": len(items),
        "by_status": dict(Counter(i.status for i in items)),
        "by_lang_type": dict(
            Counter(f"{i.lang}/{i.type}" for i in items if i.status == "approved")
        ),
        "by_split": dict(Counter(i.split for i in items if i.status == "approved")),
        "fast": sum(i.fast for i in items),
    }
    out = path.with_name("FROZEN.json")
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    typer.echo(json.dumps(summary, indent=2))
