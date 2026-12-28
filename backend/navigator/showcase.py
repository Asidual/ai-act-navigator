"""The static showcase (design `docs/superpowers/specs/2026-12-28-showcase-design.md`).

`record` asks a running local API the demo scenarios and keeps the Server-Sent Events as
they arrive, with their times, for the web UI to replay without an API. `results` writes
the measured numbers from committed run files. Nothing recorded is edited."""

import json
import re
import time
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import typer

from navigator.config import REPO_ROOT, get_settings
from navigator.eval.answers import AnswerRun, answer_outcomes
from navigator.eval.gate import SAME_INPUTS
from navigator.eval.retrieval import EvalRun, git_sha
from navigator.eval.stats import bootstrap_ci, wilson

app = typer.Typer(no_args_is_help=True, help="Static showcase: recorded answers and results.")

OUT = REPO_ROOT / "frontend" / "showcase"
PROVISIONS = ("aia/art_50", "aia/art_5", "aia/art_27")
GOLDEN_NOTE = (
    "{n} questions in English and Italian, apart from the ones used for tuning. The set is "
    "synthetic: written and judged by local models, audited by Claude agents, not reviewed "
    "by a person."
)


def timed_events(
    lines: Iterable[str], clock: Callable[[], float] = time.perf_counter
) -> list[dict[str, Any]]:
    """The events of an SSE body, each with the ms since the call at which it was complete."""
    started = clock()
    events, name, data = [], "message", []
    for line in lines:
        if line.startswith("event:"):
            name = line[6:].strip()
        elif line.startswith("data:"):
            data.append(line[5:].removeprefix(" "))
        elif not line and data:
            t = round((clock() - started) * 1000, 1)
            events.append({"t": t, "event": name, "data": json.loads("\n".join(data))})
            name, data = "message", []
    return events


def check_session(scenario: dict[str, Any], events: list[dict[str, Any]]) -> None:
    """A session is kept only if it ended, and in an error only when that was provoked."""
    last = events[-1]["event"] if events else None
    expected = "error" if "model_down" in scenario["faults"] else "final"
    if last != expected:
        raise ValueError(f"{scenario['id']}: the stream ended with {last}, not {expected}")


def _pct(value: float) -> str:
    return f"{value * 100:.0f} %"


def _interval(bounds: tuple[float, float] | None) -> str | None:
    return None if bounds is None else f"{bounds[0] * 100:.0f}–{bounds[1] * 100:.0f} %"


def _mean_row(label: str, values: list[float], note: str | None) -> dict[str, Any]:
    return {"label": label, "value": _pct(float(np.mean(values))),
            "interval": _interval(bootstrap_ci(values)), "note": note}  # fmt: skip


def _share_row(label: str, flags: list[bool], note: str | None = None) -> dict[str, Any]:
    return {"label": label, "value": f"{sum(flags)} of {len(flags)}",
            "interval": _interval(wilson(sum(flags), len(flags))), "note": note}  # fmt: skip


def results(retrieval: EvalRun, answers: AnswerRun, sources: list[str]) -> dict[str, Any]:
    """The Results tab: `test` numbers of one configuration, from its two run files."""
    r, a = retrieval.meta, answers.meta
    if r.get("split") != "test" or a.get("split") != "test":
        raise ValueError("the showcase reports the test split only")
    if r.get("fast") or r.get("lang") or a.get("limit"):
        raise ValueError("a partial run is not a result: use runs on the whole split")
    same = (*SAME_INPUTS, "embedder", "reranker", "candidates", "search_expand",
            "search_expand_langs", "passages", "search_max_recitals")  # fmt: skip
    for key in same:
        if r.get(key) != a.get(key):
            raise ValueError(f"{key} differs between the two runs: not one configuration")
    out = answer_outcomes(answers.items, answers.threshold)
    m = answers.metrics
    rows = [
        _mean_row("Right provision among the first 5 passages",
                  [i.recall["recall@5"] for i in retrieval.items], "recall@5"),
        _mean_row("Right provision among the passages the model reads",
                  [i.recall["recall@shown"] for i in retrieval.items],
                  f"{r['passages']} passages, after cross-reference expansion"),
        _share_row("Answerable questions answered", list(out["answered_answerable"].values()),
                   "answered is not the same as answered right"),
        _share_row("Questions the law does not answer, refused",
                   list(out["refused_unanswerable"].values())),
        _mean_row("Expected provisions cited", list(out["citation_recall_all"].values()),
                  "a refusal counts as none cited"),
        {"label": "Cited provisions that were expected or acceptable",
         "value": _pct(m["citation_precision"]), "interval": None, "note": "citation precision"},
        {"label": "Answers whose citations all point to a passage shown",
         "value": _pct(m["citation_valid_rate"]), "interval": None,
         "note": "it does not prove that the passage supports the sentence"},
        {"label": "Time per answer, median", "value": f"{m['latency_p50_ms'] / 1000:.1f} s",
         "interval": None, "note": f"95 % of answers within {m['latency_p95_ms'] / 1000:.1f} s"},
        {"label": "First word of the answer, median",
         "value": f"{m['first_token_p50_ms'] / 1000:.1f} s", "interval": None, "note": None},
    ]  # fmt: skip
    model = str(a["model"]).split("/")[-1]
    setup = (
        f"{r['embedder']} and full text, {r['candidates']} candidates reranked by "
        f"{r['reranker']}, {r['passages']} passages, answers by {model}, all on one laptop."
    )
    return {"golden": GOLDEN_NOTE.format(n=len(answers.items)), "setup": setup,
            "rows": rows, "sources": sources}  # fmt: skip


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


@app.command("results")
def write_results(
    retrieval: Path = typer.Option(..., help="Run file of `eval retrieval --as-answered`, test."),
    answers: Path = typer.Option(..., help="Run file of `eval answers`, test."),
) -> None:
    """Write the Results tab from two committed `test` runs of one configuration."""
    data = results(
        EvalRun.model_validate_json(retrieval.read_text(encoding="utf-8")),
        AnswerRun.model_validate_json(answers.read_text(encoding="utf-8")),
        [p.resolve().relative_to(REPO_ROOT).as_posix() for p in (retrieval, answers)],
    )
    _write(OUT / "results.json", data)
    for row in data["rows"]:
        typer.echo(f"{row['label']}: {row['value']} ({row['interval']})")


@app.command()
def record(
    machine: str = typer.Option(..., help="What it ran on, as the page will say it."),
    api: str = typer.Option("http://127.0.0.1:8000", help="API started with DEMO_FAULTS=true."),
    only: str = typer.Option(None, help="Comma-separated scenario ids (default: all)."),
) -> None:
    """Ask the running API every demo scenario and store its events for the showcase."""
    import httpx

    scenarios_file = get_settings().eval_dir.parent / "demo" / "scenarios.json"
    scenarios = json.loads(scenarios_file.read_text(encoding="utf-8"))
    wanted = set(only.split(",")) if only else {s["id"] for s in scenarios}
    if unknown := wanted - {s["id"] for s in scenarios}:
        raise typer.BadParameter(f"unknown scenarios: {sorted(unknown)}")
    with httpx.Client(base_url=api, timeout=600.0) as client:
        for s in scenarios:
            if s["id"] not in wanted:
                continue
            body = {"question": s["question"], "lang": s["lang"], "faults": s["faults"]}
            with client.stream("POST", "/v1/ask", json=body) as response:
                response.raise_for_status()
                events = timed_events(response.iter_lines())
            check_session(s, events)
            session = {**{k: s[k] for k in ("id", "question", "lang", "faults")},
                       "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
                       "events": events}  # fmt: skip
            _write(OUT / "sessions" / f"{s['id']}.json", session)
            typer.echo(f"{s['id']}: {len(events)} events, {events[-1]['t'] / 1000:.1f} s")
        _write(OUT / "system.json", client.get("/v1/system").raise_for_status().json())
        for provision in PROVISIONS:
            for lang in ("en", "it"):
                view = client.get(f"/v1/provision/{provision}", params={"lang": lang})
                name = re.sub("/", "_", provision)
                _write(OUT / "provisions" / f"{name}.{lang}.json", view.raise_for_status().json())
    _write(OUT / "scenarios.json", scenarios)
    recorded = [json.loads((OUT / "sessions" / f"{s['id']}.json").read_text(encoding="utf-8"))
                for s in scenarios]  # fmt: skip
    _write(OUT / "recording.json", {
        "recorded_at": min(r["recorded_at"] for r in recorded),
        "commit": git_sha(),
        "machine": machine,
        "sessions": [{k: r[k] for k in ("id", "question", "lang", "faults")} for r in recorded],
        "provisions": list(PROVISIONS),
    })  # fmt: skip
    typer.echo(f"-> {OUT}")
