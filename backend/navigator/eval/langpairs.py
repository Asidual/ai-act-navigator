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

from navigator.eval.gate import SAME_INPUTS
from navigator.eval.metrics import covers
from navigator.eval.retrieval import EvalRun, ItemResult, paired_change
from navigator.eval.stats import mcnemar, paired_bootstrap_diff
from navigator.golden.schema import GoldenItem

CANDIDATE_STAGES = ("dense", "lexical", "fused")
TOP = 5
# The dev gate and the test adoption rule, fixed before the runs they judge (design,
# "Calls made after the builder check"), counted on recall@5 in items.
IT_NET_MIN = 2.0  # Italian: summed per-item change over all answerable Italian dev items
IT_ORIGINALS_NET_MIN = 0.0  # the Italian items written in Italian must not lose overall
OTHER_GROSS_LOSS_MAX = 1.0  # the other language: summed drops of the items that fell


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


def _translation(pairs: list[tuple[ItemResult, ItemResult]]) -> dict[str, Any]:
    """The translated side of each pair against its original, whatever the language: what
    translating a question costs (or gains)."""
    out: dict[str, Any] = {"n": len(pairs)}
    if not pairs:
        return out
    for metric, value in (("recall@5", lambda x: x.recall["recall@5"]), ("mrr", lambda x: x.rr)):
        original, translated = [value(s) for s, _ in pairs], [value(t) for _, t in pairs]
        out[metric] = {
            "original": round(float(np.mean(original)), 4),
            "translated": round(float(np.mean(translated)), 4),
            "diff": round(float(np.mean(translated) - np.mean(original)), 4),
            "ci": paired_bootstrap_diff(translated, original),
        }
    return out


def _in_top(item: ItemResult, pid: str) -> bool:
    """The provision is covered by one of the final top 5 hits (after any expansion), by the
    recall rule."""
    whole = [not p for p in item.partial] if item.partial else [True] * len(item.hits)
    return any(covers(h, pid, w) for h, w in list(zip(item.hits, whole, strict=True))[:TOP])


def _lost_at(it: ItemResult, en: ItemResult, window: int) -> dict[str, str]:
    """For each expected provision the English top 5 finds and the Italian one misses: never
    among the `window` fused Italian candidates ("candidates"), or among them but reranked
    below the top 5 ("rerank"). A provision both sides miss is not an Italian loss."""
    fused = it.stages.get("fused", {})
    out = {}
    for pid in it.expected:
        if _in_top(it, pid) or not _in_top(en, pid):
            continue
        first = fused.get(pid)
        out[pid] = "candidates" if first is None or first > window else "rerank"
    return out


def pair_report(
    run: EvalRun, golden: list[GoldenItem], within: int | None = None, golden_sha: str | None = None
) -> dict[str, Any]:
    """Paired English-Italian comparison by stage over the pairs scored on both sides.
    `within`: the candidate window, by default the run's candidates; `golden_sha`: the set's
    sha, which the run must have been scored on."""
    scored_on = run.meta.get("golden_sha256")
    if golden_sha and scored_on and scored_on != golden_sha:
        raise ValueError(
            f"run scored on golden {scored_on[:8]}, the set is {golden_sha[:8]}: rescore it "
            "(eval rescore --file)"
        )
    results = {r.id: r for r in run.items}
    if any(r.stages is None for r in results.values()):
        raise ValueError("run has no stage trace; rerun eval retrieval with --stages")
    if any(not {"fused", "rerank"} <= r.stages.keys() for r in results.values()):
        raise ValueError("stage trace has no fused or rerank list: lang-pairs needs a "
                         "hybrid_rerank run")  # fmt: skip
    within = within or int(run.meta.get("candidates") or 50)
    questions = {g.id: g.question for g in golden}
    groups: dict[str, list[tuple[ItemResult, ItemResult]]] = {
        "all": [],
        "en>it": [],
        "it>en": [],
    }
    paired = lang_pairs(golden)
    kept = {p.translation for p in paired}
    skipped = [g.id for g in golden if g.origin == "translated" and g.id not in kept]
    losses, source_translation = [], []
    for p in paired:
        if p.source not in results or p.translation not in results:
            skipped.append(p.translation)
            continue
        a, b = results[p.source], results[p.translation]
        source_translation.append((a, b))
        en, it = (a, b) if a.lang == "en" else (b, a)
        groups["all"].append((en, it))
        groups[p.direction].append((en, it))
        groups.setdefault(en.type, []).append((en, it))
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
                    "it_lost_at": _lost_at(it, en, within),
                    "en_stages": en.stages,
                    "it_stages": it.stages,
                }
            )
    return {
        "n_pairs": len(groups["all"]),
        "skipped": skipped,
        "within": within,
        "groups": {key: _group(sides, within) for key, sides in groups.items()},
        "translation": _translation(source_translation),
        "losses": losses,
    }


def _shared(base: EvalRun, new: EvalRun) -> list[tuple[ItemResult, ItemResult]]:
    first = {r.id: r for r in base.items}
    return [(first[r.id], r) for r in new.items if r.id in first]


def _change(pairs: list[tuple[ItemResult, ItemResult]]) -> list[float]:
    return [b.recall["recall@5"] - a.recall["recall@5"] for a, b in pairs]


def _gross_loss(pairs: list[tuple[ItemResult, ItemResult]]) -> float:
    return round(sum(-d for d in _change(pairs) if d < 0), 6)


def _same_inputs(base: EvalRun, new: EvalRun) -> None:
    for key in SAME_INPUTS:
        if base.meta.get(key) != new.meta.get(key):
            raise ValueError(
                f"{key.removesuffix('_sha256')} differs ({base.meta.get(key)} vs "
                f"{new.meta.get(key)}): runs on different inputs are not comparable"
            )


def dev_gate(base: EvalRun, new: EvalRun, golden: list[GoldenItem]) -> dict[str, Any]:
    """Does `new` earn a `test` run? Italian gains at least two items net over all its
    answerable `dev` items, its original (not translated) items do not lose overall, and
    English loses at most one item gross."""
    _same_inputs(base, new)
    origin = {g.id: g.origin for g in golden}
    pairs = _shared(base, new)
    italian = [(a, b) for a, b in pairs if b.lang == "it"]
    originals = [(a, b) for a, b in italian if origin.get(b.id) != "translated"]
    gate = {
        "it_net": round(sum(_change(italian)), 6),
        "it_originals_net": round(sum(_change(originals)), 6),
        "en_gross_loss": _gross_loss([(a, b) for a, b in pairs if b.lang == "en"]),
    }
    gate["passes"] = (
        gate["it_net"] >= IT_NET_MIN
        and gate["it_originals_net"] >= IT_ORIGINALS_NET_MIN
        and gate["en_gross_loss"] <= OTHER_GROSS_LOSS_MAX
    )
    return gate


def adoption_rule(base: EvalRun, new: EvalRun, lang: str) -> dict[str, Any]:
    """The `test` rule for one language: adopted if the paired bootstrap 95 % interval of
    that language's recall@5 change lies above 0 and the other language loses at most one
    item gross. (Not named `test_*`: pytest would collect it.)"""
    _same_inputs(base, new)
    change = paired_change(base, new, key="recall@5", lang=lang)
    other = [(a, b) for a, b in _shared(base, new) if b.lang != lang]
    rule = {
        "lang": lang,
        "n": change["n"],
        "change": change.get("change"),
        "ci": change.get("ci"),
        "other_gross_loss": _gross_loss(other),
    }
    rule["adopted"] = bool(
        change["n"] and change["ci"][0] > 0 and rule["other_gross_loss"] <= OTHER_GROSS_LOSS_MAX
    )
    return rule
