"""Run the golden set through a retriever and aggregate retrieval metrics and latency."""

import subprocess
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import Any

import numpy as np
from pydantic import BaseModel, Field

from navigator.config import REPO_ROOT
from navigator.eval.metrics import recall_at_k, reciprocal_rank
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


class EvalRun(BaseModel):
    meta: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, float] = Field(default_factory=dict)  # n, recall@k, mrr
    by_lang: dict[str, dict[str, float]] = Field(default_factory=dict)
    by_type: dict[str, dict[str, float]] = Field(default_factory=dict)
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


def select_items(items: Iterable[GoldenItem], split: str, fast: bool) -> list[GoldenItem]:
    return [i for i in items if i.split == split and (i.fast or not fast)]


def _aggregate(results: list[ItemResult], ks: tuple[int, ...]) -> dict[str, float]:
    if not results:
        return {"n": 0}
    out: dict[str, float] = {"n": len(results)}
    for k in ks:
        out[f"recall@{k}"] = round(float(np.mean([r.recall[f"recall@{k}"] for r in results])), 4)
    out["mrr"] = round(float(np.mean([r.rr for r in results])), 4)
    return out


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


def run_retrieval_eval(
    items: list[GoldenItem],
    retriever,
    mode: str,
    ks: tuple[int, ...] = (1, 3, 5, 8),
    candidates: int = 50,
    meta: dict[str, Any] | None = None,
    partial: set[str] | None = None,
) -> EvalRun:
    """Score approved, answerable items; contested items are listed, never scored.

    `partial`: chunk ids that do not hold their provision's whole text (see
    `metrics.partial_chunk_ids`); they match only their own provision or its ancestors."""
    partial = partial or set()
    scored = [i for i in items if i.status == "approved" and i.type != "unanswerable"]
    contested = [i.id for i in items if i.status == "contested"]
    k_max = max(ks)
    results: list[ItemResult] = []
    for item in scored:
        found = retriever.search(
            item.question, item.lang, mode=mode, k=k_max, candidates=candidates
        )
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
                recall={
                    f"recall@{k}": recall_at_k(pids, item.expected_provisions, k, whole) for k in ks
                },
                rr=rr,
                timings_ms=found.timings_ms,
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
            "ks": list(ks),
            "date": datetime.now(UTC).isoformat(timespec="seconds"),
            "git_sha": git_sha(),
        },
        metrics=_aggregate(results, ks),
        by_lang={key: _aggregate(rs, ks) for key, rs in sorted(groups["lang"].items())},
        by_type={key: _aggregate(rs, ks) for key, rs in sorted(groups["type"].items())},
        latency_ms=_latency(results),
        contested=contested,
        items=results,
    )
