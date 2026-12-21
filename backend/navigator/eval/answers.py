"""Answer evaluation: abstention, citation validity, citation precision/recall, latency.

The run calls the answer graph with the relevance gate off (threshold 0) and records each
item's best relevance, so the gate's threshold is tuned offline on `dev` with `sweep`:
at threshold t an item abstains when the model or the citation check abstained, or when its
best relevance is below t.
"""

import json
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel, Field

from navigator.eval.metrics import covers
from navigator.eval.retrieval import git_sha
from navigator.golden.schema import GoldenItem

MARKS = ("first_candidates", "first_passages", "first_token")
THRESHOLDS = [0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7]


class AnswerItemResult(BaseModel):
    id: str
    lang: str
    type: str
    question: str
    expected: list[str]
    answer: str
    abstained: bool  # by the model or the citation check (the gate is off in the run)
    reason: str
    top_relevance: float | None
    cited: list[str]  # provision ids of the cited passages, in order
    retried: bool
    timings_ms: dict[str, float]
    coverage: str | None = None  # the source grader's verdict; None when not graded
    acceptable: list[str] = Field(default_factory=list)  # also right to cite (golden v2)
    # ms from the start to the provisional list, the reranked passages and the first answer
    # text (phase D); empty in runs made before
    marks_ms: dict[str, float] = Field(default_factory=dict)
    # The passages the model was shown, as provision ids in order, and whether each chunk
    # lacks part of its provision's text (`metrics.partial_chunk_ids`); None in runs made
    # before 2026-12-21 (gap analysis, E1)
    shown: list[str] | None = None
    shown_partial: list[bool] | None = None


class AnswerRun(BaseModel):
    meta: dict[str, Any] = Field(default_factory=dict)
    threshold: float = 0.0  # the gate threshold `metrics` are reported at
    metrics: dict[str, float | None] = Field(default_factory=dict)  # None: empty group
    sweep: list[dict[str, float | None]] = Field(default_factory=list)
    items: list[AnswerItemResult] = Field(default_factory=list)


def _abstains(item: AnswerItemResult, threshold: float) -> bool:
    gated = item.top_relevance is None or item.top_relevance < threshold
    return item.abstained or gated


def _shown(item: AnswerItemResult, expected: str) -> bool:
    """Was `expected` among the passages the model was shown (by the recall rule)?"""
    partial = item.shown_partial or [False] * len(item.shown or [])
    return any(
        covers(p, expected, not part) for p, part in zip(item.shown or [], partial, strict=True)
    )


def _cited_share(item: AnswerItemResult) -> float:
    return sum(any(covers(c, e) for c in item.cited) for e in item.expected) / len(item.expected)


def _shown_metrics(answerable: list[AnswerItemResult], threshold: float) -> dict[str, float | None]:
    """Share of expected provisions shown to the model, and share of those it cited when
    it answered; None when the run did not record the passages shown."""
    scored = [i for i in answerable if i.expected]
    if not scored or any(i.shown is None for i in scored):
        return {"shown_recall": None, "cited_when_shown": None}
    shown = [sum(_shown(i, e) for e in i.expected) / len(i.expected) for i in scored]
    pairs = [
        (i, e) for i in scored if not _abstains(i, threshold) for e in i.expected if _shown(i, e)
    ]
    cited = [float(any(covers(c, e) for c in i.cited)) for i, e in pairs]
    return {"shown_recall": _mean(shown), "cited_when_shown": _mean(cited)}


def _mean(values: list[float]) -> float | None:
    """None for an empty group: no items is not a score of zero."""
    return round(float(np.mean(values)), 4) if values else None


def answer_outcomes(items: list[AnswerItemResult], threshold: float) -> dict[str, dict]:
    """Per-item outcomes behind the headline metrics, keyed by item id, so two runs on
    the same items can be compared item by item: unanswerable refused, answerable
    answered, citation recall of each answer that cites something, and citation recall of
    every answerable item (a refusal, or an answer citing nothing, counts 0)."""
    unanswerable = [i for i in items if i.type == "unanswerable"]
    answerable = [i for i in items if i.type != "unanswerable"]
    answered = [i for i in answerable if not _abstains(i, threshold) and i.cited]
    return {
        "refused_unanswerable": {i.id: _abstains(i, threshold) for i in unanswerable},
        "answered_answerable": {i.id: not _abstains(i, threshold) for i in answerable},
        "citation_recall": {
            i.id: sum(any(covers(c, e) for c in i.cited) for e in i.expected) / len(i.expected)
            for i in answered
            if i.expected
        },
        "citation_recall_all": {
            i.id: _cited_share(i) if not _abstains(i, threshold) and i.cited else 0.0
            for i in answerable
            if i.expected
        },
    }


def _mark_percentiles(items: list[AnswerItemResult]) -> dict[str, float | None]:
    """p50 / p95 of each latency mark over the items that have it (an answer the model
    refused streams no token); None when no item has it."""
    out: dict[str, float | None] = {}
    for mark in MARKS:
        values = [i.marks_ms[f"{mark}_ms"] for i in items if f"{mark}_ms" in i.marks_ms]
        for q in (50, 95):
            out[f"{mark}_p{q}_ms"] = round(float(np.percentile(values, q)), 1) if values else None
    return out


def answer_metrics(items: list[AnswerItemResult], threshold: float) -> dict[str, float | None]:
    unanswerable = [i for i in items if i.type == "unanswerable"]
    answerable = [i for i in items if i.type != "unanswerable"]
    outcomes = answer_outcomes(items, threshold)
    abstain_u = _mean([float(v) for v in outcomes["refused_unanswerable"].values()])
    answer_a = _mean([float(v) for v in outcomes["answered_answerable"].values()])
    # The model was asked and the gate let it through: did its citations survive the check?
    attempted = [
        i for i in items
        if (i.top_relevance or 0) >= threshold and i.reason in ("answered", "citation_check")
    ]  # fmt: skip
    valid = _mean([float(i.reason == "answered") for i in attempted])
    answered = [i for i in answerable if not _abstains(i, threshold) and i.cited]
    # An unanswerable question refused, or answered as explicitly partial ("the provisions
    # do not say ..."): both tell the user the texts do not settle it.
    flagged_u = _mean(
        [float(_abstains(i, threshold) or i.coverage == "partial") for i in unanswerable]
    )
    partial_a = _mean([float(i.coverage == "partial") for i in answered])
    precision = [
        sum(any(covers(c, e) for e in i.expected + i.acceptable) for c in i.cited) / len(i.cited)
        for i in answered
    ]
    recall = list(outcomes["citation_recall"].values())
    recall_all = list(outcomes["citation_recall_all"].values())
    totals = [sum(i.timings_ms.values()) for i in items]
    both = abstain_u is not None and answer_a is not None
    return {
        "n": len(items),
        "n_unanswerable": len(unanswerable),
        "n_answerable": len(answerable),
        "n_answered": len(answered),
        "abstain_on_unanswerable": abstain_u,
        "answer_on_answerable": answer_a,
        "balanced": round((abstain_u + answer_a) / 2, 4) if both else None,
        "abstain_or_partial_on_unanswerable": flagged_u,
        "partial_on_answerable": partial_a,
        "citation_valid_rate": valid,
        "citation_precision": _mean(precision),
        "citation_recall": _mean(recall),
        "citation_recall_all": _mean(recall_all),
        **_shown_metrics(answerable, threshold),
        "latency_p50_ms": round(float(np.percentile(totals, 50)), 1) if totals else 0.0,
        "latency_p95_ms": round(float(np.percentile(totals, 95)), 1) if totals else 0.0,
        **_mark_percentiles(items),
    }


def sweep(
    items: list[AnswerItemResult], thresholds: Iterable[float]
) -> list[dict[str, float | None]]:
    return [{"threshold": t, **answer_metrics(items, t)} for t in thresholds]


def best_threshold(rows: list[dict[str, float | None]]) -> float:
    """Highest balanced score; ties go to the lower threshold (fewer needless abstentions).
    Rows without a balanced score (no answerable or no unanswerable items) are skipped."""
    scored = [r for r in rows if r.get("balanced") is not None]
    if not scored:
        raise ValueError("no row has a balanced score: the run needs both kinds of question")
    return max(scored, key=lambda r: (r["balanced"], -r["threshold"]))["threshold"]


def _load_checkpoint(path: Path, key: dict[str, Any]) -> dict[str, "AnswerItemResult"]:
    """Items already answered by an interrupted run of the same setup (same meta, same
    commit); a checkpoint of another setup is refused rather than mixed in."""
    if not path.exists():
        return {}
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines or json.loads(lines[0]) != {"checkpoint_of": key}:
        raise ValueError(
            f"{path} is the checkpoint of another setup or commit; delete it to start over"
        )
    done = (AnswerItemResult.model_validate_json(line) for line in lines[1:])
    return {item.id: item for item in done}


def select_answer_items(
    golden: Iterable[GoldenItem], split: str, limit: int = 0, originals: bool = False
) -> list[GoldenItem]:
    """The approved items of `split` to answer; `originals` leaves out the translated
    pairs of golden v4, so a run stays on the items of the runs made before them."""
    items = [
        i for i in golden
        if i.status == "approved" and i.split == split
        and not (originals and i.origin == "translated")
    ]  # fmt: skip
    return items[:limit] if limit else items


def run_answer_eval(
    items: list[GoldenItem],
    graph,
    meta: dict[str, Any],
    progress=None,
    checkpoint: Path | None = None,
    partial: set[str] | None = None,
) -> AnswerRun:
    """Answer every item. With `checkpoint`, each result is appended to that file as soon
    as it is ready, so an interrupted run resumes where it stopped; the caller removes it
    once the run file is written. `partial`: chunk ids that lack part of their provision's
    text, to mark the passages shown."""
    partial = partial or set()
    from navigator.answer import graph as graph_module

    key = {**meta, "git_sha": git_sha()}
    done = _load_checkpoint(checkpoint, key) if checkpoint else {}
    if checkpoint and not checkpoint.exists():
        checkpoint.parent.mkdir(parents=True, exist_ok=True)
        checkpoint.write_text(
            json.dumps({"checkpoint_of": key}) + "\n", encoding="utf-8", newline="\n"
        )
    results = []
    for n, golden in enumerate(items, start=1):
        if golden.id in done:
            results.append(done[golden.id])
            continue
        result = graph_module.answer(golden.question, golden.lang, graph)
        # with the source check on, the prompt holds only the passages the grader kept
        seen = result.passages
        if result.relevant is not None:
            seen = [result.passages[n - 1] for n in result.relevant if 0 < n <= len(seen)]
        results.append(
            AnswerItemResult(
                id=golden.id,
                lang=golden.lang,
                type=golden.type,
                question=golden.question,
                expected=golden.expected_provisions,
                answer=result.answer,
                abstained=result.abstained,
                reason=result.reason,
                top_relevance=result.top_relevance,
                cited=[c.provision_id for c in result.citations],
                retried=result.retried,
                timings_ms=result.timings_ms,
                coverage=result.coverage,
                acceptable=golden.acceptable_provisions,
                marks_ms=result.marks_ms,
                shown=[h.provision_id for h in seen],
                shown_partial=[h.chunk_id in partial for h in seen],
            )  # fmt: skip
        )
        if checkpoint:
            with checkpoint.open("a", encoding="utf-8", newline="\n") as f:
                f.write(results[-1].model_dump_json() + "\n")
        if progress:
            progress(n, len(items), results[-1])
    rows = sweep(results, THRESHOLDS)
    meta = {**meta, "git_sha": git_sha(), "created": datetime.now(UTC).isoformat()}
    return AnswerRun(meta=meta, threshold=0.0, metrics=rows[0], sweep=rows, items=results)


def apply_threshold(run: AnswerRun, threshold: float) -> AnswerRun:
    """The run reported at `threshold`: its metrics become that row of the sweep."""
    (row,) = [r for r in run.sweep if r["threshold"] == threshold]
    return run.model_copy(update={"threshold": threshold, "metrics": row})


def rescore(run: AnswerRun, golden: list[GoldenItem], golden_sha: str) -> AnswerRun:
    """The same answers scored against another version of the golden set: each item takes
    the new type and provisions; items the new set rejects or lacks are dropped. The model
    is not called again, so the comparison isolates the change of labels."""
    by_id = {g.id: g for g in golden if g.status == "approved"}
    items = [
        i.model_copy(
            update={
                "type": by_id[i.id].type,
                "expected": by_id[i.id].expected_provisions,
                "acceptable": by_id[i.id].acceptable_provisions,
            }
        )
        for i in run.items
        if i.id in by_id
    ]
    rows = sweep(items, THRESHOLDS)
    meta = {
        **run.meta,
        "golden_sha256": golden_sha,
        "rescored_from_golden": run.meta.get("golden_sha256"),
    }
    metrics = next((r for r in rows if r["threshold"] == run.threshold), rows[0])
    return AnswerRun(meta=meta, threshold=run.threshold, metrics=metrics, sweep=rows, items=items)
