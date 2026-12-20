"""English against Italian on the translated pairs of golden v4, stage by stage.

Each pair is one `dev` question and its translation into the other language, with the same
expected provisions, so a difference between the two sides is the language (or the
translation), not the question. A traced run (`eval retrieval --stages`) says where each
expected provision sits in the dense, lexical, fused and reranked lists; this module
compares the two sides of every pair on each stage, with a paired 95 % interval, split by
translation direction, and lists the pairs Italian loses with the stage where it lost them.
Design: `docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`.
"""

from typing import Any, Literal

import numpy as np
from pydantic import BaseModel

from navigator.eval.retrieval import EvalRun, ItemResult
from navigator.eval.stats import mcnemar, paired_bootstrap_diff
from navigator.golden.schema import GoldenItem

CANDIDATE_STAGES = ("dense", "lexical", "fused")
TOP = 5


class LangPair(BaseModel):
    source: str
    translation: str
    direction: Literal["en>it", "it>en"]


def lang_pairs(golden: list[GoldenItem]) -> list[LangPair]:
    """Approved translations whose source is approved, in the set's order."""
    by_id = {g.id: g for g in golden}
    out = []
    for g in golden:
        src = by_id.get(g.translation_of or "")
        if g.origin == "translated" and g.status == "approved" and src and src.status == "approved":
            out.append(LangPair(source=src.id, translation=g.id, direction=f"{src.lang}>{g.lang}"))
    return out


def _within(stage: dict[str, int | None], window: int) -> float:
    """Share of expected provisions at rank `window` or better in one stage."""
    if not stage:
        return 0.0
    return sum(rank is not None and rank <= window for rank in stage.values()) / len(stage)


def _compare(en: list[float], it: list[float]) -> dict[str, Any]:
    return {
        "en": round(float(np.mean(en)), 4),
        "it": round(float(np.mean(it)), 4),
        "diff": round(float(np.mean(it) - np.mean(en)), 4),
        "ci": paired_bootstrap_diff(it, en),
    }


def _group(sides: list[tuple[ItemResult, ItemResult]], window: int) -> dict[str, Any]:
    if not sides:
        return {"n": 0}
    out: dict[str, Any] = {"n": len(sides)}
    for stage in CANDIDATE_STAGES:
        out[f"{stage}@{window}"] = _compare(
            [_within(en.stages.get(stage, {}), window) for en, _ in sides],
            [_within(it.stages.get(stage, {}), window) for _, it in sides],
        )
    out["recall@5"] = _compare(
        [en.recall["recall@5"] for en, _ in sides], [it.recall["recall@5"] for _, it in sides]
    )
    out["mrr"] = _compare([en.rr for en, _ in sides], [it.rr for _, it in sides])
    out["all5_mcnemar"] = mcnemar(
        [en.recall["recall@5"] == 1.0 for en, _ in sides],
        [it.recall["recall@5"] == 1.0 for _, it in sides],
    )
    return out


def _lost_at(it: ItemResult, window: int) -> dict[str, str]:
    """For each expected provision the Italian top 5 misses: never among the `window` fused
    candidates ("candidates"), or among them but reranked below the top 5 ("rerank")."""
    fused, rerank = it.stages.get("fused", {}), it.stages.get("rerank", {})
    out = {}
    for pid in it.expected:
        rank = rerank.get(pid)
        if rank is not None and rank <= TOP:
            continue
        first = fused.get(pid)
        out[pid] = "candidates" if first is None or first > window else "rerank"
    return out


def pair_report(run: EvalRun, golden: list[GoldenItem], within: int = 50) -> dict[str, Any]:
    """Paired English-Italian comparison by stage over the pairs scored on both sides."""
    results = {r.id: r for r in run.items}
    if any(r.stages is None for r in results.values()):
        raise ValueError("run has no stage trace; rerun eval retrieval with --stages")
    questions = {g.id: g.question for g in golden}
    groups: dict[str, list[tuple[ItemResult, ItemResult]]] = {
        "all": [],
        "en>it": [],
        "it>en": [],
    }
    skipped, losses = [], []
    for p in lang_pairs(golden):
        if p.source not in results or p.translation not in results:
            skipped.append(p.translation)
            continue
        a, b = results[p.source], results[p.translation]
        en, it = (a, b) if a.lang == "en" else (b, a)
        groups["all"].append((en, it))
        groups[p.direction].append((en, it))
        if it.recall["recall@5"] < en.recall["recall@5"]:
            losses.append(
                {
                    "en_id": en.id,
                    "it_id": it.id,
                    "direction": p.direction,
                    "expected": it.expected,
                    "en_question": questions.get(en.id, ""),
                    "it_question": questions.get(it.id, ""),
                    "en_recall@5": en.recall["recall@5"],
                    "it_recall@5": it.recall["recall@5"],
                    "it_lost_at": _lost_at(it, within),
                    "en_stages": en.stages,
                    "it_stages": it.stages,
                }
            )
    return {
        "n_pairs": len(groups["all"]),
        "skipped": skipped,
        "within": within,
        "groups": {key: _group(sides, within) for key, sides in groups.items()},
        "losses": losses,
    }
