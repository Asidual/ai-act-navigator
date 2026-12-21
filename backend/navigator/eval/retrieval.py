"""Run the golden set through a retriever and aggregate retrieval metrics and latency."""

import subprocess
from collections import defaultdict
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel, Field

from navigator.config import REPO_ROOT
from navigator.eval.metrics import recall_at_k, reciprocal_rank, stage_ranks
from navigator.eval.stats import paired_bootstrap_diff
from navigator.golden.schema import GoldenItem


class ItemResult(BaseModel):
    id: str
    lang: str
    type: str
    expected: list[str]
    hits: list[str]  # provision ids in rank order
    partial: list[bool] = Field(default_factory=list)  # hit chunk lacks part of its text
    first_rank: int | None  # rank of the first covering hit
    recall: dict[str, float]  # "recall@k" -> value
    rr: float
    timings_ms: dict[str, float]
    pair: str | None = None  # golden v3 multi-hop pair kind
    chars5: float | None = None  # mean characters of the top 5 passages (None: not recorded)
    # With `--stages`: per stage ("dense", "lexical", "fused", "rerank"), the rank of each
    # expected provision in that stage's list (None: absent). None: not recorded.
    stages: dict[str, dict[str, int | None]] | None = None


class EvalRun(BaseModel):
    meta: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, float] = Field(default_factory=dict)  # n, recall@k, mrr
    by_lang: dict[str, dict[str, float]] = Field(default_factory=dict)
    by_type: dict[str, dict[str, float]] = Field(default_factory=dict)
    # multi-hop items by pair kind; items of golden v1/v2 (no pair) are "v1"
    by_pair: dict[str, dict[str, float]] = Field(default_factory=dict)
    latency_ms: dict[str, dict[str, float]] = Field(default_factory=dict)  # key -> p50, p95
    contested: list[str] = Field(default_factory=list)
    items: list[ItemResult] = Field(default_factory=list)


def git_sha() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
        )
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        )  # fmt: skip
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return out.stdout.strip() + ("-dirty" if is_dirty(dirty.stdout) else "")


def is_dirty(porcelain: str) -> bool:
    """Uncommitted changes other than the eval's own outputs: runs rewrite the tracked files
    in `eval/results/`, which says nothing about the code that produced them."""
    paths = [line[3:] for line in porcelain.splitlines() if line.strip()]
    return any(not path.startswith("eval/results/") for path in paths)


def select_items(
    items: Iterable[GoldenItem], split: str, fast: bool, lang: str | None = None
) -> list[GoldenItem]:
    return [
        i for i in items
        if i.status == "approved" and i.split == split and (i.fast or not fast)
        and (lang is None or i.lang == lang)
    ]  # fmt: skip


def _aggregate(results: list[ItemResult], ks: tuple[int, ...]) -> dict[str, float]:
    if not results:
        return {"n": 0}
    out: dict[str, float] = {"n": len(results)}
    for k in ks:
        out[f"recall@{k}"] = round(float(np.mean([r.recall[f"recall@{k}"] for r in results])), 4)
    if all("recall@shown" in r.recall for r in results):
        out["recall@shown"] = round(float(np.mean([r.recall["recall@shown"] for r in results])), 4)
    out["mrr"] = round(float(np.mean([r.rr for r in results])), 4)
    if all(r.chars5 is not None for r in results):
        out["chars@5"] = round(float(np.mean([r.chars5 for r in results])), 1)
    return out


def _by_pair(results: list[ItemResult], ks: tuple[int, ...]) -> dict[str, dict[str, float]]:
    groups: dict[str, list[ItemResult]] = {}
    for r in results:
        if r.type == "multi_hop":
            groups.setdefault(r.pair or "v1", []).append(r)
    return {key: _aggregate(rs, ks) for key, rs in sorted(groups.items())}


def paired_change(
    a: "EvalRun",
    b: "EvalRun",
    key: str = "recall@5",
    type: str | None = None,
    pair: str | None = None,
    lang: str | None = None,
    groups: dict[str, str] | None = None,
) -> dict[str, Any]:
    """`b` against `a` on the items both runs scored (optionally one type, one pair kind,
    one language),
    for `key` = a recall@k or `mrr` (each item's reciprocal rank):
    the means, the change b - a with its paired-bootstrap 95 % interval, and how many items
    fell (`lost`) or rose (`gained`). With `groups` (item id -> question, see
    `question_groups`; an id it lacks is its own question) the interval resamples
    questions, and `n_groups` says how many there were."""

    def value(r: ItemResult) -> float:
        return r.rr if key == "mrr" else r.recall[key]

    first = {r.id: r for r in a.items}
    shared = [
        (value(first[r.id]), value(r), r.id)
        for r in b.items
        if r.id in first
        and (type is None or r.type == type)
        and (pair is None or (r.pair or "v1") == pair)
        and (lang is None or r.lang == lang)
    ]
    if not shared:
        return {"n": 0}
    xs, ys = [x for x, _, _ in shared], [y for _, y, _ in shared]
    keys = None if groups is None else [groups.get(i, i) for _, _, i in shared]
    out = {
        "n": len(shared),
        "a": round(float(np.mean(xs)), 4),
        "b": round(float(np.mean(ys)), 4),
        "change": round(float(np.mean(ys) - np.mean(xs)), 4),
        "ci": paired_bootstrap_diff(ys, xs, groups=keys),
        "lost": sum(y < x for x, y, _ in shared),
        "gained": sum(y > x for x, y, _ in shared),
    }
    if keys is not None:
        out["n_groups"] = len(set(keys))
    return out


def question_groups(golden: Iterable[GoldenItem]) -> dict[str, str]:
    """Item id -> the question it asks: a translation (golden v4) goes with its source."""
    return {g.id: g.translation_of or g.id for g in golden}


def _latency(results: list[ItemResult]) -> dict[str, dict[str, float]]:
    series: dict[str, list[float]] = defaultdict(list)
    for r in results:
        for key, value in r.timings_ms.items():
            series[key].append(value)
        series["total"].append(sum(r.timings_ms.values()))
    return {
        key: {
            "p50": round(float(np.percentile(values, 50)), 2),
            "p95": round(float(np.percentile(values, 95)), 2),
        }
        for key, values in series.items()
    }


def _with_shown(recall: dict[str, float], shown_k: int | None) -> dict[str, float]:
    """`recall` plus `recall@shown`, the recall at the passages the answer model is shown."""
    return recall if shown_k is None else {**recall, "recall@shown": recall[f"recall@{shown_k}"]}


def run_retrieval_eval(
    items: list[GoldenItem],
    retriever,
    mode: str,
    ks: tuple[int, ...] = (1, 3, 5, 8),
    candidates: int = 50,
    meta: dict[str, Any] | None = None,
    partial: set[str] | None = None,
    expand=None,
    parent: bool = False,
    stages: bool = False,
    options_for: Callable[[str], dict] | None = None,
    shown_k: int | None = None,
) -> EvalRun:
    """Score approved, answerable items; contested items are listed, never scored.

    `partial`: chunk ids that do not hold their provision's whole text (see
    `metrics.partial_chunk_ids`); they match only their own provision or its ancestors.
    `expand` (`retrieval.expand.Expand`) and `parent` are passed to the search when set.
    `stages` records where each expected provision sits in every stage of the search.

    `options_for(lang)` adds search options per language and `shown_k` is the number of
    passages the answer model is shown: together they search as the answer path does
    (`eval retrieval --as-answered`). The search then returns `shown_k` hits, the cutoffs
    above it are dropped, and each item's `recall@shown` is its recall at `shown_k`."""
    if shown_k is not None:
        ks = tuple(sorted({k for k in ks if k <= shown_k} | {shown_k}))
    partial = partial or set()
    scored = [i for i in items if i.status == "approved" and i.type != "unanswerable"]
    contested = [i.id for i in items if i.status == "contested"]
    k_max = max(ks)
    options: dict[str, Any] = {}
    if expand is not None:
        options["expand"] = expand
    if parent:
        options["parent"] = True
    if stages:
        options["trace"] = True
    results: list[ItemResult] = []
    for item in scored:
        extra = options_for(item.lang) if options_for is not None else {}
        found = retriever.search(
            item.question, item.lang, mode=mode, k=k_max, candidates=candidates,
            **options, **extra,
        )  # fmt: skip
        pids = [h.provision_id for h in found.hits]
        flags = [h.chunk_id in partial for h in found.hits]
        whole = [not f for f in flags]
        rr = reciprocal_rank(pids, item.expected_provisions, whole)
        results.append(
            ItemResult(
                id=item.id,
                lang=item.lang,
                type=item.type,
                expected=item.expected_provisions,
                hits=pids,
                partial=flags,
                first_rank=round(1 / rr) if rr else None,
                recall=_with_shown(
                    {
                        f"recall@{k}": recall_at_k(pids, item.expected_provisions, k, whole)
                        for k in ks
                    },
                    shown_k,
                ),  # fmt: skip
                rr=rr,
                timings_ms=found.timings_ms,
                pair=item.pair,
                chars5=float(np.mean([len(h.passage) for h in found.hits[:5]]))
                if found.hits
                else 0.0,
                stages={
                    stage: stage_ranks(ids, item.expected_provisions, partial)
                    for stage, ids in found.stages.items()
                }
                if stages and found.stages is not None
                else None,
            )
        )
    groups: dict[str, dict[str, list[ItemResult]]] = {"lang": {}, "type": {}}
    for r in results:
        groups["lang"].setdefault(r.lang, []).append(r)
        groups["type"].setdefault(r.type, []).append(r)
    return EvalRun(
        meta={
            **(meta or {}),
            "mode": mode,
            "candidates": candidates,
            "expand": expand.model_dump() if expand is not None else None,
            "parent": parent,
            "stages": stages,
            "ks": list(ks),
            "shown_k": shown_k,
            "date": datetime.now(UTC).isoformat(timespec="seconds"),
            "git_sha": git_sha(),
        },
        metrics=_aggregate(results, ks),
        by_lang={key: _aggregate(rs, ks) for key, rs in sorted(groups["lang"].items())},
        by_type={key: _aggregate(rs, ks) for key, rs in sorted(groups["type"].items())},
        by_pair=_by_pair(results, ks),
        latency_ms=_latency(results),
        contested=contested,
        items=results,
    )


def rescore(run: EvalRun, golden: list[GoldenItem], golden_sha: str) -> EvalRun:
    """The stored hits of a run scored against another version of the golden set. Items the
    new set no longer scores are dropped; items it newly scores were never searched in this
    run and are listed in `meta.not_retrieved`, not invented."""
    ks = tuple(run.meta.get("ks") or (1, 3, 5, 8))
    scored = {g.id: g for g in golden if g.status == "approved" and g.type != "unanswerable"}
    results: list[ItemResult] = []
    for r in run.items:
        if (g := scored.get(r.id)) is None:
            continue
        whole = [not p for p in r.partial] if r.partial else None
        rr = reciprocal_rank(r.hits, g.expected_provisions, whole)
        recall = _with_shown(
            {f"recall@{k}": recall_at_k(r.hits, g.expected_provisions, k, whole) for k in ks},
            run.meta.get("shown_k"),
        )
        results.append(
            r.model_copy(
                update={
                    "type": g.type,
                    "pair": g.pair,
                    "expected": g.expected_provisions,
                    "first_rank": round(1 / rr) if rr else None,
                    "recall": recall,
                    "rr": rr,
                    # stage ranks are of the provisions expected when the run was made
                    "stages": r.stages if g.expected_provisions == r.expected else None,
                }
            )
        )
    seen = {r.id for r in run.items}
    groups: dict[str, dict[str, list[ItemResult]]] = {"lang": {}, "type": {}}
    for r in results:
        groups["lang"].setdefault(r.lang, []).append(r)
        groups["type"].setdefault(r.type, []).append(r)
    split = (
        {run.meta["split"]} if run.meta.get("split") else {g.split for g in golden if g.id in seen}
    )
    fast, lang = bool(run.meta.get("fast")), run.meta.get("lang")
    not_retrieved = sorted(
        i for i, g in scored.items()
        if i not in seen and g.split in split and (g.fast or not fast)
        and (not lang or g.lang == lang)
    )  # fmt: skip
    meta = {
        **run.meta,
        "golden_sha256": golden_sha,
        "rescored_from_golden": run.meta.get("golden_sha256"),
        "not_retrieved": not_retrieved,
    }
    return run.model_copy(
        update={
            "meta": meta,
            "metrics": _aggregate(results, ks),
            "by_lang": {key: _aggregate(rs, ks) for key, rs in sorted(groups["lang"].items())},
            "by_type": {key: _aggregate(rs, ks) for key, rs in sorted(groups["type"].items())},
            "by_pair": _by_pair(results, ks),
            "contested": [g.id for g in golden if g.status == "contested" and g.id in seen],
            "items": results,
        }
    )


def rescore_file(path: Path, golden: list[GoldenItem], golden_sha: str) -> EvalRun:
    """`rescore` one run file in place (e.g. the CI baseline, `eval/baselines/`); git keeps
    the old version. A run already scored on `golden_sha` is left as it is, so running it
    twice keeps the record of the set it was rescored from."""
    stored = EvalRun.model_validate_json(path.read_text(encoding="utf-8"))
    if stored.meta.get("golden_sha256") == golden_sha:
        return stored
    run = rescore(stored, golden, golden_sha)
    path.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    return run
