"""The gate for the answer context (design `docs/superpowers/specs/2026-12-21-answer-context-
design.md`), fixed in code before the runs it judges.

The candidate (more passages, a recital cap) must first show more of the expected
provisions to the model without losing any (retrieval rule, no model), then make the model
cite more of them over three runs a side without answering what it should refuse (answer
rule). The thresholds come from the committed `dev` runs of today's configuration: they
refuse 10 of 12 unanswerable questions and answer 70-72 of 74 answerable ones."""

from typing import Any

import numpy as np

from navigator.eval.answers import AnswerRun, answer_outcomes
from navigator.eval.gate import SAME_INPUTS
from navigator.eval.retrieval import EvalRun, paired_change, question_groups
from navigator.eval.stats import paired_bootstrap_diff
from navigator.golden.schema import GoldenItem

REFUSED_MIN = 9 / 12  # unanswerable questions refused, mean over the runs
ANSWERED_MIN = 70 / 74  # answerable questions answered, mean over the runs
PRECISION_MIN = 0.60  # citation precision, mean over the runs


def _same_inputs(runs: list[dict[str, Any]]) -> None:
    for key in SAME_INPUTS:
        values = {meta.get(key) for meta in runs}
        if len(values) > 1:
            raise ValueError(
                f"{key.removesuffix('_sha256')} differs between the runs "
                f"({sorted(map(str, values))}): runs on different inputs are not comparable"
            )


def retrieval_rule(base: EvalRun, new: EvalRun, golden: list[GoldenItem]) -> dict[str, Any]:
    """`recall@shown` of `new` against `base`, paired over questions: passes if it rises,
    its 95 % interval lies above 0 and no item loses."""
    _same_inputs([base.meta, new.meta])
    if any("recall@shown" not in run.metrics for run in (base, new)):
        raise ValueError("both runs need recall@shown: make them with eval retrieval --as-answered")
    change = paired_change(base, new, key="recall@shown", groups=question_groups(golden))
    passes = change["change"] > 0 and change["ci"][0] > 0 and change["lost"] == 0
    return {**change, "passes": bool(passes)}


def _per_item(runs: list[AnswerRun], outcome: str) -> dict[str, float]:
    """Mean over the runs of one per-item outcome."""
    values = [answer_outcomes(run.items, run.threshold)[outcome] for run in runs]
    return {i: float(np.mean([float(v[i]) for v in values])) for i in values[0]}


def _mean_metric(runs: list[AnswerRun], key: str) -> float | None:
    values = [run.metrics.get(key) for run in runs]
    return None if any(v is None for v in values) else round(float(np.mean(values)), 4)


def answer_rule(base: list[AnswerRun], new: list[AnswerRun]) -> dict[str, Any]:
    """Three answer runs a side on the same items: passes if the mean citation recall over
    all answerable items rises with a paired 95 % interval above 0, and the candidate's
    runs refuse at least 9 of 12 unanswerable questions, answer at least 70 of 74
    answerable ones and keep citation precision at 0.60 or more, on average."""
    runs = base + new
    if not base or not new:
        raise ValueError("the answer rule needs runs on both sides")
    _same_inputs([run.meta for run in runs])
    if (
        any(not run.items for run in runs)
        or len({tuple(sorted(i.id for i in run.items)) for run in runs}) > 1
    ):
        raise ValueError("the runs answered different items: use the same split and options")
    a, b = _per_item(base, "citation_recall_all"), _per_item(new, "citation_recall_all")
    shared = sorted(a)
    xs, ys = [a[i] for i in shared], [b[i] for i in shared]
    recall = {
        "n": len(shared),
        "a": round(float(np.mean(xs)), 4),
        "b": round(float(np.mean(ys)), 4),
        "change": round(float(np.mean(ys) - np.mean(xs)), 4),
        "ci": paired_bootstrap_diff(ys, xs),
        "lost": sum(y < x for x, y in zip(xs, ys, strict=True)),
        "gained": sum(y > x for x, y in zip(xs, ys, strict=True)),
    }
    shares = {
        key: {
            "a": round(float(np.mean(list(_per_item(base, key).values()))), 4),
            "b": round(float(np.mean(list(_per_item(new, key).values()))), 4),
        }
        for key in ("refused_unanswerable", "answered_answerable")
    }
    precision = {side: _mean_metric(runs_, "citation_precision")
                 for side, runs_ in (("a", base), ("b", new))}  # fmt: skip
    first_token = {side: _mean_metric(runs_, "first_token_p50_ms")
                   for side, runs_ in (("a", base), ("b", new))}  # fmt: skip
    passes = (
        recall["change"] > 0
        and recall["ci"][0] > 0
        and shares["refused_unanswerable"]["b"] >= REFUSED_MIN
        and shares["answered_answerable"]["b"] >= ANSWERED_MIN
        and (precision["b"] or 0.0) >= PRECISION_MIN
    )
    return {
        "runs": {"a": len(base), "b": len(new)},
        "citation_recall_all": recall,
        **shares,
        "citation_precision": precision,
        "first_token_p50_ms": first_token,
        "passes": bool(passes),
    }
